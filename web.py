"""Flask web interface for KYC/KYB Daily Digest — for Vercel deployment."""

import logging
from datetime import date, datetime, timezone

from flask import Flask, render_template

from config import ANTHROPIC_API_KEY
from sources.rss_feeds import fetch_all_rss
from sources.hackernews import fetch_hackernews
from sources.reddit import fetch_all_reddit
from processor.filter import filter_and_deduplicate
from processor.summarizer import analyze_articles
from digest.formatter import render_html

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


@app.route("/")
def index():
    return render_template("index.html", error_message=None), 200


@app.route("/generate", methods=["POST"])
def generate():
    if not ANTHROPIC_API_KEY:
        return render_template("index.html", error_message="ANTHROPIC_API_KEY is not set."), 200

    try:
        logger.info("Fetching articles from all sources...")
        articles = []
        articles.extend(fetch_all_rss())
        articles.extend(fetch_hackernews())
        articles.extend(fetch_all_reddit())
        logger.info("Fetched %d articles total", len(articles))

        articles = filter_and_deduplicate(articles)
        logger.info("%d articles after filtering", len(articles))

        if not articles:
            return render_template(
                "index.html",
                error_message="No relevant KYC/KYB articles found today.",
            ), 200

        analysis = analyze_articles(articles)
        html = render_html(articles, analysis, date.today())
        logger.info("Digest generated successfully")
        return html, 200

    except Exception as exc:
        logger.error("Digest generation failed: %s", exc)
        return render_template("index.html", error_message=str(exc)), 200


@app.route("/health")
def health():
    return {"status": "ok", "time": datetime.now(tz=timezone.utc).isoformat()}, 200


if __name__ == "__main__":
    app.run(debug=False, port=5000)
