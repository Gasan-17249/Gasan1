"""HackerNews API fetcher for KYC/KYB Daily Digest."""

import logging
from datetime import datetime, timezone
from typing import Optional

import requests

from config import HACKERNEWS_QUERIES, ALL_KEYWORDS
from sources.base import Article

logger = logging.getLogger(__name__)

HN_SEARCH_URL = "https://hn.algolia.com/api/v1/search_by_date"
FETCH_TIMEOUT = 10


def _search_hackernews(query: str, hours_back: int = 48) -> list[dict]:
    """Search HackerNews via Algolia API."""
    from datetime import timedelta
    cutoff = int((datetime.now(tz=timezone.utc) - timedelta(hours=hours_back)).timestamp())

    try:
        resp = requests.get(
            HN_SEARCH_URL,
            params={
                "query": query,
                "tags": "(story,comment)",
                "numericFilters": f"created_at_i>{cutoff}",
                "hitsPerPage": 20,
            },
            timeout=FETCH_TIMEOUT,
            headers={"User-Agent": "KYC-KYB-Digest/1.0"},
        )
        resp.raise_for_status()
        return resp.json().get("hits", [])
    except Exception as exc:
        logger.warning("HackerNews search failed for '%s': %s", query, exc)
        return []


def fetch_hackernews(hours_back: int = 48) -> list[Article]:
    """Fetch KYC/KYB-relevant items from HackerNews."""
    seen_ids: set[str] = set()
    articles: list[Article] = []

    for query in HACKERNEWS_QUERIES:
        for hit in _search_hackernews(query, hours_back):
            object_id = hit.get("objectID", "")
            if object_id in seen_ids:
                continue
            seen_ids.add(object_id)

            title = hit.get("title") or hit.get("comment_text", "")[:120] or ""
            url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('story_id', object_id)}"
            if not title:
                continue

            published_at = None
            created_ts = hit.get("created_at_i")
            if created_ts:
                published_at = datetime.fromtimestamp(created_ts, tz=timezone.utc)

            articles.append(Article(
                title=title,
                url=url,
                source="HackerNews",
                source_category="tech",
                published_at=published_at,
                summary=hit.get("comment_text", "")[:400] or None,
                author=hit.get("author"),
            ))

    logger.info("Fetched %d items from HackerNews", len(articles))
    return articles
