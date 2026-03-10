"""Reddit JSON API fetcher for KYC/KYB Daily Digest (no auth required)."""

import logging
import time
from datetime import datetime, timezone

import requests

from config import REDDIT_SUBREDDITS, ALL_KEYWORDS, MAX_ARTICLES_PER_SOURCE
from sources.base import Article

logger = logging.getLogger(__name__)

REDDIT_HEADERS = {
    "User-Agent": "KYC-KYB-Digest/1.0 (news aggregator; contact admin@example.com)"
}
FETCH_TIMEOUT = 10
RATE_LIMIT_DELAY = 1.0  # seconds between requests to be a good citizen


def _is_relevant(text: str) -> bool:
    """Quick check if text contains any KYC/KYB keyword."""
    lower = text.lower()
    return any(kw in lower for kw in ALL_KEYWORDS)


def fetch_subreddit(subreddit: str, hours_back: int = 48) -> list[Article]:
    """Fetch recent posts from a subreddit via the public JSON API."""
    from datetime import timedelta
    cutoff = (datetime.now(tz=timezone.utc) - timedelta(hours=hours_back)).timestamp()

    url = f"https://www.reddit.com/r/{subreddit}/new.json"
    articles: list[Article] = []

    try:
        resp = requests.get(
            url,
            params={"limit": MAX_ARTICLES_PER_SOURCE},
            headers=REDDIT_HEADERS,
            timeout=FETCH_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        logger.warning("Failed to fetch r/%s: %s", subreddit, exc)
        return articles

    posts = data.get("data", {}).get("children", [])
    for post in posts:
        p = post.get("data", {})
        created_utc = p.get("created_utc", 0)
        if created_utc < cutoff:
            continue

        title = p.get("title", "").strip()
        post_id = p.get("id", "")
        url = p.get("url") or f"https://www.reddit.com{p.get('permalink', '')}"
        selftext = p.get("selftext", "").strip()

        if not title:
            continue

        # Filter: only include if title or body is relevant
        combined = f"{title} {selftext}"
        if not _is_relevant(combined):
            continue

        published_at = datetime.fromtimestamp(created_utc, tz=timezone.utc) if created_utc else None

        articles.append(Article(
            title=title,
            url=url,
            source=f"r/{subreddit}",
            source_category="community",
            published_at=published_at,
            summary=selftext[:400] if selftext else None,
            author=p.get("author"),
        ))

    logger.info("Fetched %d relevant posts from r/%s", len(articles), subreddit)
    return articles


def fetch_all_reddit(hours_back: int = 48) -> list[Article]:
    """Fetch from all configured subreddits."""
    all_articles: list[Article] = []
    for subreddit in REDDIT_SUBREDDITS:
        all_articles.extend(fetch_subreddit(subreddit, hours_back))
        time.sleep(RATE_LIMIT_DELAY)  # respect Reddit's rate limits
    return all_articles
