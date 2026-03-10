"""RSS feed fetcher for KYC/KYB Daily Digest."""

import logging
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Optional

import feedparser
import requests

from config import RSS_FEEDS, MAX_ARTICLES_PER_SOURCE
from sources.base import Article

logger = logging.getLogger(__name__)

FETCH_TIMEOUT = 15


def _parse_date(entry: feedparser.FeedParserDict) -> Optional[datetime]:
    """Extract and normalize published date from a feed entry."""
    for attr in ("published_parsed", "updated_parsed", "created_parsed"):
        val = getattr(entry, attr, None)
        if val:
            try:
                import time
                ts = time.mktime(val)
                return datetime.fromtimestamp(ts, tz=timezone.utc)
            except Exception:
                pass

    for attr in ("published", "updated"):
        raw = getattr(entry, attr, None)
        if raw:
            try:
                return parsedate_to_datetime(raw)
            except Exception:
                pass

    return None


def _clean_html(text: Optional[str]) -> Optional[str]:
    """Strip basic HTML tags from text."""
    if not text:
        return None
    import re
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text or None


def fetch_rss_feed(feed_config: dict) -> list[Article]:
    """Fetch articles from a single RSS feed."""
    name = feed_config["name"]
    url = feed_config["url"]
    category = feed_config.get("category", "general")

    articles = []
    try:
        logger.info("Fetching RSS: %s", name)
        response = requests.get(url, timeout=FETCH_TIMEOUT, headers={
            "User-Agent": "KYC-KYB-Digest/1.0 (news aggregator)"
        })
        response.raise_for_status()
        feed = feedparser.parse(response.content)
    except Exception as exc:
        logger.warning("Failed to fetch %s: %s", name, exc)
        return articles

    for entry in feed.entries[:MAX_ARTICLES_PER_SOURCE]:
        title = _clean_html(getattr(entry, "title", None)) or ""
        link = getattr(entry, "link", None) or getattr(entry, "id", None) or ""
        if not title or not link:
            continue

        # Extract best available summary / content
        summary = None
        for attr in ("summary", "description", "content"):
            raw = getattr(entry, attr, None)
            if isinstance(raw, list) and raw:
                raw = raw[0].get("value", "")
            if raw:
                summary = _clean_html(str(raw))
                if summary:
                    break

        articles.append(Article(
            title=title,
            url=link,
            source=name,
            source_category=category,
            published_at=_parse_date(entry),
            summary=summary[:500] if summary else None,
            author=getattr(entry, "author", None),
            tags=[t.get("term", "") for t in getattr(entry, "tags", []) if t.get("term")],
        ))

    logger.info("Fetched %d articles from %s", len(articles), name)
    return articles


def fetch_all_rss() -> list[Article]:
    """Fetch articles from all configured RSS feeds."""
    all_articles: list[Article] = []
    for feed_config in RSS_FEEDS:
        all_articles.extend(fetch_rss_feed(feed_config))
    return all_articles
