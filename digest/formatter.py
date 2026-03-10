"""Digest formatters (HTML and plain text) for KYC/KYB Daily Digest."""

import os
import logging
from collections import defaultdict
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Optional

from jinja2 import Environment, FileSystemLoader, select_autoescape

from sources.base import Article

logger = logging.getLogger(__name__)

TEMPLATES_DIR = Path(__file__).parent.parent / "templates"


def _format_date(dt: Optional[datetime]) -> str:
    if not dt:
        return "Unknown"
    return dt.strftime("%b %d, %H:%M UTC")


def _build_template_context(
    articles: list[Article],
    analysis: dict,
    digest_date: date,
) -> dict:
    """Build the Jinja2 template context from articles and Claude analysis."""
    # Map article index -> article
    article_map = {i + 1: a for i, a in enumerate(articles)}

    # Build categorized article info
    cat_info: dict[str, list[tuple]] = defaultdict(list)
    for item in analysis.get("categorized_articles", []):
        idx = item.get("article_index")
        article = article_map.get(idx)
        if not article:
            continue
        category = item.get("category", "Other KYC/KYB News")
        cat_info[category].append((article, item))

    # Top stories
    top_story_indices = analysis.get("top_stories", [])
    top_stories = [
        (i, article_map[i])
        for i in top_story_indices
        if i in article_map
    ]

    # Executive summary paragraphs
    exec_summary = analysis.get("executive_summary", "")
    exec_paragraphs = [p.strip() for p in exec_summary.split("\n") if p.strip()]

    stats = analysis.get("digest_stats", {})
    stats["total_articles"] = len(articles)

    return {
        "date": digest_date.strftime("%B %d, %Y"),
        "generated_at": datetime.now(tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        "executive_summary_paragraphs": exec_paragraphs,
        "key_themes": analysis.get("key_themes", []),
        "top_stories": top_stories,
        "articles_by_category": dict(cat_info),
        "regulatory_watch": analysis.get("regulatory_watch", "N/A"),
        "technology_spotlight": analysis.get("technology_spotlight", "N/A"),
        "stats": stats,
    }


def render_html(
    articles: list[Article],
    analysis: dict,
    digest_date: Optional[date] = None,
) -> str:
    """Render the digest as an HTML string."""
    if digest_date is None:
        digest_date = date.today()

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        autoescape=select_autoescape(["html"]),
    )
    env.filters["format_date"] = _format_date

    template = env.get_template("digest.html")
    context = _build_template_context(articles, analysis, digest_date)
    return template.render(**context)


def render_text(
    articles: list[Article],
    analysis: dict,
    digest_date: Optional[date] = None,
) -> str:
    """Render the digest as a plain-text string."""
    if digest_date is None:
        digest_date = date.today()

    lines = []
    sep = "=" * 70

    lines.append(sep)
    lines.append("KYC & KYB DAILY DIGEST")
    lines.append(digest_date.strftime("%B %d, %Y"))
    lines.append(sep)
    lines.append("")

    # Stats
    stats = analysis.get("digest_stats", {})
    lines.append(f"Total Articles: {len(articles)}  |  "
                 f"Regulatory: {stats.get('regulatory_count', 0)}  |  "
                 f"Technology: {stats.get('technology_count', 0)}  |  "
                 f"Fraud: {stats.get('fraud_count', 0)}")
    lines.append("")

    # Executive Summary
    lines.append("-" * 70)
    lines.append("EXECUTIVE SUMMARY")
    lines.append("-" * 70)
    lines.append(analysis.get("executive_summary", ""))
    lines.append("")

    # Key Themes
    themes = analysis.get("key_themes", [])
    if themes:
        lines.append("-" * 70)
        lines.append("KEY THEMES TODAY")
        lines.append("-" * 70)
        for theme in themes:
            lines.append(f"  • {theme}")
        lines.append("")

    # Top Stories
    article_map = {i + 1: a for i, a in enumerate(articles)}
    top_story_indices = analysis.get("top_stories", [])
    if top_story_indices:
        lines.append("-" * 70)
        lines.append("TOP STORIES")
        lines.append("-" * 70)
        for rank, idx in enumerate(top_story_indices, 1):
            article = article_map.get(idx)
            if not article:
                continue
            lines.append(f"\n{rank}. {article.title}")
            lines.append(f"   Source: {article.source}  |  {_format_date(article.published_at)}")
            lines.append(f"   {article.url}")
            if article.ai_summary or article.summary:
                lines.append(f"   {article.ai_summary or article.summary}")
        lines.append("")

    # Regulatory Watch
    reg_watch = analysis.get("regulatory_watch", "N/A")
    if reg_watch and reg_watch != "N/A":
        lines.append("-" * 70)
        lines.append("REGULATORY WATCH")
        lines.append("-" * 70)
        lines.append(reg_watch)
        lines.append("")

    # Technology Spotlight
    tech_spot = analysis.get("technology_spotlight", "N/A")
    if tech_spot and tech_spot != "N/A":
        lines.append("-" * 70)
        lines.append("TECHNOLOGY SPOTLIGHT")
        lines.append("-" * 70)
        lines.append(tech_spot)
        lines.append("")

    # All Articles
    lines.append("-" * 70)
    lines.append("ALL ARTICLES BY CATEGORY")
    lines.append("-" * 70)

    cat_groups: dict[str, list] = defaultdict(list)
    for item in analysis.get("categorized_articles", []):
        idx = item.get("article_index")
        article = article_map.get(idx)
        if article:
            cat_groups[item.get("category", "Other")].append((article, item))

    for category, items in cat_groups.items():
        lines.append(f"\n[ {category.upper()} ]")
        for article, info in items:
            lines.append(f"\n  • {article.title}")
            lines.append(f"    {article.source}  |  {_format_date(article.published_at)}  |  {info.get('importance','').upper()}")
            lines.append(f"    {article.url}")
            if info.get("one_line_summary"):
                lines.append(f"    {info['one_line_summary']}")
            if info.get("why_it_matters"):
                lines.append(f"    → {info['why_it_matters']}")

    lines.append("")
    lines.append(sep)
    lines.append(f"Generated: {datetime.now(tz=timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}")
    lines.append(sep)

    return "\n".join(lines)


def save_digest(
    html_content: str,
    text_content: str,
    output_dir: str,
    digest_date: Optional[date] = None,
) -> tuple[str, str]:
    """Save HTML and text digest files. Returns (html_path, text_path)."""
    if digest_date is None:
        digest_date = date.today()

    os.makedirs(output_dir, exist_ok=True)
    date_str = digest_date.strftime("%Y-%m-%d")

    html_path = os.path.join(output_dir, f"kyc-kyb-digest-{date_str}.html")
    text_path = os.path.join(output_dir, f"kyc-kyb-digest-{date_str}.txt")

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    with open(text_path, "w", encoding="utf-8") as f:
        f.write(text_content)

    logger.info("Digest saved: %s", html_path)
    logger.info("Digest saved: %s", text_path)
    return html_path, text_path
