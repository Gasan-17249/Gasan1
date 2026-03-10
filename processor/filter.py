"""Article filtering and deduplication for KYC/KYB Daily Digest."""

import logging
import re
from urllib.parse import urlparse

from config import PRIMARY_KEYWORDS, SECONDARY_KEYWORDS, MAX_ARTICLES_FOR_DIGEST
from sources.base import Article

logger = logging.getLogger(__name__)


def _score_relevance(article: Article) -> int:
    """Score how relevant an article is to KYC/KYB topics."""
    text = f"{article.title} {article.summary or ''} {' '.join(article.tags)}".lower()
    score = 0

    # Primary keywords are worth more
    for kw in PRIMARY_KEYWORDS:
        if kw in text:
            score += 3

    for kw in SECONDARY_KEYWORDS:
        if kw in text:
            score += 1

    return score


def _normalize_url(url: str) -> str:
    """Normalize URL for deduplication (strip tracking params, fragments)."""
    try:
        parsed = urlparse(url)
        # Keep scheme + netloc + path only
        return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/").lower()
    except Exception:
        return url.lower()


def _title_fingerprint(title: str) -> str:
    """Create a normalized title fingerprint for near-duplicate detection."""
    # Lowercase, remove punctuation, collapse whitespace
    t = re.sub(r"[^\w\s]", "", title.lower())
    t = re.sub(r"\s+", " ", t).strip()
    # Take first 60 chars as fingerprint
    return t[:60]


def filter_and_deduplicate(articles: list[Article]) -> list[Article]:
    """Score, filter, deduplicate, and sort articles by relevance."""
    # Score all articles
    for article in articles:
        article.relevance_score = _score_relevance(article)

    # Filter out irrelevant articles
    relevant = [a for a in articles if article.relevance_score > 0]
    # Re-filter properly (was checking wrong variable above)
    relevant = []
    for article in articles:
        article.relevance_score = _score_relevance(article)
        if article.relevance_score > 0:
            relevant.append(article)

    logger.info("Relevance filter: %d/%d articles kept", len(relevant), len(articles))

    # Deduplicate by URL
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    deduped: list[Article] = []

    for article in relevant:
        norm_url = _normalize_url(article.url)
        title_fp = _title_fingerprint(article.title)

        if norm_url in seen_urls or title_fp in seen_titles:
            continue

        seen_urls.add(norm_url)
        seen_titles.add(title_fp)
        deduped.append(article)

    logger.info("Deduplication: %d/%d articles kept", len(deduped), len(relevant))

    # Sort by relevance score (desc), then by date (desc)
    deduped.sort(
        key=lambda a: (
            a.relevance_score,
            a.published_at.timestamp() if a.published_at else 0,
        ),
        reverse=True,
    )

    # Cap at max articles
    result = deduped[:MAX_ARTICLES_FOR_DIGEST]
    logger.info("Final article count: %d", len(result))
    return result
