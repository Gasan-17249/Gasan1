"""Claude-powered summarization for KYC/KYB Daily Digest."""

import json
import logging
from datetime import date
from typing import Optional

import anthropic

from config import ANTHROPIC_API_KEY, CLAUDE_MODEL
from sources.base import Article

logger = logging.getLogger(__name__)

# KYC/KYB digest categories
CATEGORIES = [
    "Regulatory & Compliance Updates",
    "Technology & Innovation",
    "Industry Challenges & Problems",
    "Company News & Partnerships",
    "Research & Reports",
    "Fraud & Financial Crime",
    "Other KYC/KYB News",
]

SYSTEM_PROMPT = """You are an expert analyst specializing in KYC (Know Your Customer),
KYB (Know Your Business), AML (Anti-Money Laundering), identity verification, and
regulatory compliance in the financial services industry.

Your job is to analyze news articles and produce a concise, insightful daily digest
for compliance professionals, fintech teams, and risk managers."""


def _build_articles_text(articles: list[Article]) -> str:
    """Format articles for Claude's context."""
    lines = []
    for i, a in enumerate(articles, 1):
        pub = a.published_at.strftime("%Y-%m-%d %H:%M UTC") if a.published_at else "Unknown date"
        lines.append(f"[{i}] **{a.title}**")
        lines.append(f"    Source: {a.source} | Date: {pub}")
        lines.append(f"    URL: {a.url}")
        if a.summary:
            lines.append(f"    Summary: {a.summary[:300]}")
        lines.append("")
    return "\n".join(lines)


def analyze_articles(articles: list[Article]) -> dict:
    """
    Use Claude to analyze articles and produce structured digest content.
    Returns a dict with keys: executive_summary, categorized_articles, themes, stats.
    """
    if not ANTHROPIC_API_KEY:
        raise ValueError("ANTHROPIC_API_KEY is not set. Please configure it in your .env file.")

    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    articles_text = _build_articles_text(articles)
    today = date.today().strftime("%B %d, %Y")

    prompt = f"""Today is {today}. Below are {len(articles)} articles related to KYC, KYB,
identity verification, AML, and compliance that were collected from various sources in the last 24-48 hours.

{articles_text}

Please analyze these articles and produce a structured daily digest. Respond with a valid JSON object
(and nothing else) in exactly this format:

{{
  "executive_summary": "2-3 paragraph executive summary highlighting the most important developments,
    trends, and themes across all articles. Write for a senior compliance or fintech professional.",

  "key_themes": [
    "Theme 1: brief description",
    "Theme 2: brief description"
  ],

  "categorized_articles": [
    {{
      "article_index": 1,
      "category": "One of: {', '.join(CATEGORIES)}",
      "one_line_summary": "One crisp sentence summarizing this article's key point",
      "importance": "high|medium|low",
      "why_it_matters": "1-2 sentences on why this matters to KYC/KYB practitioners"
    }}
  ],

  "top_stories": [1, 3, 7],

  "regulatory_watch": "Summary of any regulatory changes, new guidance, enforcement actions,
    or upcoming compliance deadlines mentioned. Write N/A if none.",

  "technology_spotlight": "Summary of notable technology developments, new products,
    vendor announcements relevant to KYC/KYB/identity. Write N/A if none.",

  "digest_stats": {{
    "total_articles": {len(articles)},
    "regulatory_count": 0,
    "technology_count": 0,
    "fraud_count": 0
  }}
}}

Important:
- article_index must match the [N] numbers from the article list above
- Be concise but insightful — practitioners are busy
- Prioritize actionable information
- The top_stories array should contain the 3-5 most important article indices"""

    logger.info("Sending %d articles to Claude for analysis...", len(articles))

    with client.messages.stream(
        model=CLAUDE_MODEL,
        max_tokens=4096,
        thinking={"type": "adaptive"},
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()

    # Extract text from response
    result_text = ""
    for block in response.content:
        if block.type == "text":
            result_text = block.text
            break

    # Parse JSON
    try:
        # Strip markdown code fences if present
        clean = result_text.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        analysis = json.loads(clean)
    except json.JSONDecodeError as exc:
        logger.error("Failed to parse Claude's JSON response: %s", exc)
        logger.debug("Raw response: %s", result_text[:500])
        # Return a minimal fallback
        analysis = {
            "executive_summary": "Unable to generate executive summary due to a parsing error.",
            "key_themes": [],
            "categorized_articles": [
                {"article_index": i + 1, "category": "Other KYC/KYB News",
                 "one_line_summary": a.title, "importance": "medium",
                 "why_it_matters": a.summary or ""}
                for i, a in enumerate(articles)
            ],
            "top_stories": list(range(1, min(4, len(articles) + 1))),
            "regulatory_watch": "N/A",
            "technology_spotlight": "N/A",
            "digest_stats": {"total_articles": len(articles), "regulatory_count": 0,
                             "technology_count": 0, "fraud_count": 0},
        }

    # Attach AI analysis back to article objects
    cat_map = {item["article_index"]: item for item in analysis.get("categorized_articles", [])}
    for i, article in enumerate(articles, 1):
        info = cat_map.get(i, {})
        article.ai_category = info.get("category", "Other KYC/KYB News")
        article.ai_summary = info.get("one_line_summary") or article.summary

    logger.info("Claude analysis complete")
    return analysis
