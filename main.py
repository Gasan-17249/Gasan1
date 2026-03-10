#!/usr/bin/env python3
"""
KYC/KYB Daily Digest
====================
Scans the internet for KYC/KYB-related news and produces an AI-powered
daily digest using Claude.

Usage:
  python main.py                    # Run once, output to ./digests/
  python main.py --hours 48         # Look back 48 hours (default: 24)
  python main.py --output ./out     # Custom output directory
  python main.py --email            # Also send via email
  python main.py --text-only        # Print digest to stdout, no file saved
  python main.py --schedule         # Run daily at 07:00 (blocking)
  python main.py --dry-run          # Fetch & filter, skip Claude (for testing)
  python main.py --mock             # Use built-in sample articles (no internet needed)
"""

import argparse
import logging
import sys
import time
from datetime import date

import schedule

from config import OUTPUT_DIR, ANTHROPIC_API_KEY
from sources.mock_data import MOCK_ARTICLES
from sources.rss_feeds import fetch_all_rss
from sources.hackernews import fetch_hackernews
from sources.reddit import fetch_all_reddit
from sources.newsapi import fetch_newsapi
from processor.filter import filter_and_deduplicate
from processor.summarizer import analyze_articles
from digest.formatter import render_html, render_text, save_digest
from digest.emailer import send_digest_email

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("kyc-kyb-digest")


def fetch_all_articles(hours_back: int = 24) -> list:
    """Fetch articles from all configured sources."""
    logger.info("Fetching from all sources (last %d hours)...", hours_back)
    articles = []

    # RSS feeds
    try:
        rss_articles = fetch_all_rss()
        articles.extend(rss_articles)
        logger.info("RSS: %d articles", len(rss_articles))
    except Exception as exc:
        logger.error("RSS fetch error: %s", exc)

    # HackerNews
    try:
        hn_articles = fetch_hackernews(hours_back=hours_back)
        articles.extend(hn_articles)
        logger.info("HackerNews: %d articles", len(hn_articles))
    except Exception as exc:
        logger.error("HackerNews fetch error: %s", exc)

    # Reddit
    try:
        reddit_articles = fetch_all_reddit(hours_back=hours_back)
        articles.extend(reddit_articles)
        logger.info("Reddit: %d articles", len(reddit_articles))
    except Exception as exc:
        logger.error("Reddit fetch error: %s", exc)

    # NewsAPI (optional — only runs if key is set)
    try:
        newsapi_articles = fetch_newsapi(hours_back=hours_back)
        articles.extend(newsapi_articles)
        if newsapi_articles:
            logger.info("NewsAPI: %d articles", len(newsapi_articles))
    except Exception as exc:
        logger.error("NewsAPI fetch error: %s", exc)

    logger.info("Total fetched: %d articles", len(articles))
    return articles


def run_digest(
    hours_back: int = 24,
    output_dir: str = OUTPUT_DIR,
    send_email: bool = False,
    text_only: bool = False,
    dry_run: bool = False,
    mock: bool = False,
) -> bool:
    """Run the full digest pipeline. Returns True on success."""
    logger.info("Starting KYC/KYB Daily Digest...")

    # 1. Fetch
    if mock:
        logger.info("Using mock articles (no internet required)")
        raw_articles = MOCK_ARTICLES
    else:
        raw_articles = fetch_all_articles(hours_back=hours_back)
    if not raw_articles:
        logger.warning("No articles fetched. Check your internet connection and sources.")
        return False

    # 2. Filter & deduplicate
    articles = filter_and_deduplicate(raw_articles)
    if not articles:
        logger.warning("No relevant KYC/KYB articles found after filtering.")
        return False

    logger.info("%d articles ready for digest", len(articles))

    if dry_run:
        logger.info("--- DRY RUN: Article titles ---")
        for i, a in enumerate(articles, 1):
            score_str = f"(score={a.relevance_score})"
            print(f"  {i:2d}. [{a.source}] {a.title} {score_str}")
        logger.info("Dry run complete. Skipping Claude analysis.")
        return True

    # 3. Analyse with Claude
    if not ANTHROPIC_API_KEY:
        logger.error("ANTHROPIC_API_KEY is not set. Cannot run AI analysis.")
        logger.info("Tip: Copy .env.example to .env and add your key.")
        return False

    try:
        analysis = analyze_articles(articles)
    except Exception as exc:
        logger.error("Claude analysis failed: %s", exc)
        return False

    # 4. Render
    today = date.today()
    html_content = render_html(articles, analysis, today)
    text_content = render_text(articles, analysis, today)

    if text_only:
        print(text_content)
        return True

    # 5. Save files
    html_path, text_path = save_digest(html_content, text_content, output_dir, today)
    print(f"\nDigest saved:")
    print(f"  HTML: {html_path}")
    print(f"  Text: {text_path}")

    # 6. (Optional) Email
    if send_email:
        send_digest_email(html_content, text_content, today)

    logger.info("Digest complete!")
    return True


def run_scheduled(
    hours_back: int = 24,
    output_dir: str = OUTPUT_DIR,
    send_email: bool = False,
    run_time: str = "07:00",
) -> None:
    """Run digest on a daily schedule (blocking)."""
    logger.info("Scheduling daily digest at %s...", run_time)

    def job():
        logger.info("Scheduled digest job starting...")
        run_digest(hours_back=hours_back, output_dir=output_dir, send_email=send_email)

    schedule.every().day.at(run_time).do(job)

    # Run immediately on start
    job()

    logger.info("Scheduler running. Press Ctrl+C to stop.")
    while True:
        schedule.run_pending()
        time.sleep(60)


def main():
    parser = argparse.ArgumentParser(
        description="KYC/KYB Daily Digest — AI-powered news aggregator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--hours", type=int, default=24,
        help="How many hours back to look for articles (default: 24)",
    )
    parser.add_argument(
        "--output", default=OUTPUT_DIR,
        help=f"Output directory for digest files (default: {OUTPUT_DIR})",
    )
    parser.add_argument(
        "--email", action="store_true",
        help="Send digest via email after generating",
    )
    parser.add_argument(
        "--text-only", action="store_true",
        help="Print plain-text digest to stdout only (no file saved)",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Fetch and filter articles, then print titles (skip Claude API)",
    )
    parser.add_argument(
        "--schedule", action="store_true",
        help="Run on daily schedule (blocking). Use with --at to set time.",
    )
    parser.add_argument(
        "--at", default="07:00",
        help="Time to run scheduled digest in HH:MM format (default: 07:00)",
    )
    parser.add_argument(
        "--mock", action="store_true",
        help="Use built-in sample articles instead of fetching (no internet needed)",
    )
    parser.add_argument(
        "--verbose", action="store_true",
        help="Enable debug logging",
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    if args.schedule:
        run_scheduled(
            hours_back=args.hours,
            output_dir=args.output,
            send_email=args.email,
            run_time=args.at,
        )
    else:
        success = run_digest(
            hours_back=args.hours,
            output_dir=args.output,
            send_email=args.email,
            text_only=args.text_only,
            dry_run=args.dry_run,
            mock=args.mock,
        )
        sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
