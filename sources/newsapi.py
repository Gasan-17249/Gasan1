"""NewsAPI fetcher for KYC/KYB Daily Digest (requires API key)."""

import logging
from datetime import datetime, timedelta, timezone
from typing import Optional

import requests

from config import NEWS_API_KEY, PRIMARY_KEYWORDS
from sources.base import Article

logger = logging.getLogger(__name__)

NEWSAPI_URL = "https://newsapi.org/v2/everything"
FETCH_TIMEOUT = 10


def fetch_newsapi(hours_back: int = 24) -> list[Article]:
    """Fetch KYC/KYB articles from NewsAPI. Returns empty list if no key configured."""
    if not NEWS_API_KEY:
        logger.debug("NEWS_API_KEY not set; skipping NewsAPI")
        return []

    from_dt = (datetime.now(tz=timezone.utc) - timedelta(hours=hours_back)).strftime("%Y-%m-%dT%H:%M:%SZ")
    query = " OR ".join(f'"{kw}"' for kw in PRIMARY_KEYWORDS[:4])

    try:
        resp = requests.get(
            NEWSAPI_URL,
            params={
                "q": query,
                "from": from_dt,
                "sortBy": "publishedAt",
                "language": "en",
                "pageSize": 50,
                "apiKey": NEWS_API_KEY,
            },
            timeout=FETCH_TIMEOUT,
            headers={"User-Agent": "KYC-KYB-Digest/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        logger.warning("NewsAPI request failed: %s", exc)
        return []

    articles: list[Article] = []
    for item in data.get("articles", []):
        title = (item.get("title") or "").strip()
        url = (item.get("url") or "").strip()
        if not title or not url or url == "https://removed.com":
            continue

        published_at: Optional[datetime] = None
        pub_str = item.get("publishedAt")
        if pub_str:
            try:
                published_at = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
            except ValueError:
                pass

        source_name = item.get("source", {}).get("name", "NewsAPI")
        description = item.get("description") or item.get("content") or ""

        articles.append(Article(
            title=title,
            url=url,
            source=source_name,
            source_category="news",
            published_at=published_at,
            summary=description[:500] if description else None,
            author=item.get("author"),
        ))

    logger.info("Fetched %d articles from NewsAPI", len(articles))
    return articles
