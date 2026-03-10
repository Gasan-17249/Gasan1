"""Flask web interface for KYC/KYB Daily Digest — for Render deployment."""

import threading
import logging
from datetime import date, datetime, timezone

from flask import Flask, redirect, url_for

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

# Shared state (single-worker gunicorn)
_state = {
    "html": None,
    "running": False,
    "error": None,
    "generated_at": None,
}

_LOADING_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <meta http-equiv="refresh" content="5"/>
  <title>Generating digest…</title>
  <style>
    body { font-family: -apple-system, sans-serif; display: flex; align-items: center;
           justify-content: center; height: 100vh; margin: 0; background: #f5f7fa; }
    .box { text-align: center; }
    .spinner { width: 48px; height: 48px; border: 5px solid #e2e8f0;
               border-top-color: #0f7ae5; border-radius: 50%;
               animation: spin 0.9s linear infinite; margin: 0 auto 20px; }
    @keyframes spin { to { transform: rotate(360deg); } }
    h2 { color: #1a3c5e; margin-bottom: 8px; }
    p  { color: #6b7280; font-size: 0.9rem; }
  </style>
</head>
<body>
  <div class="box">
    <div class="spinner"></div>
    <h2>Generating your digest…</h2>
    <p>Fetching live news and analysing with Claude AI.<br>This takes about 60 seconds. Page will refresh automatically.</p>
  </div>
</body>
</html>"""

_HOME_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>KYC/KYB Daily Digest</title>
  <style>
    body {{ font-family: -apple-system, sans-serif; display: flex; align-items: center;
           justify-content: center; height: 100vh; margin: 0; background: #f5f7fa; }}
    .box {{ text-align: center; max-width: 480px; padding: 40px; }}
    h1 {{ color: #1a3c5e; margin-bottom: 8px; }}
    p  {{ color: #6b7280; margin-bottom: 28px; }}
    form button {{ background: #0f7ae5; color: #fff; border: none; padding: 14px 32px;
                  border-radius: 8px; font-size: 1rem; cursor: pointer; }}
    form button:hover {{ background: #0d6bc9; }}
    .err {{ color: #dc2626; font-size: 0.85rem; margin-top: 16px; }}
  </style>
</head>
<body>
  <div class="box">
    <h1>KYC &amp; KYB Daily Digest</h1>
    <p>AI-powered daily summary of KYC/KYB news from RSS feeds, HackerNews, and Reddit.</p>
    <form method="post" action="/generate">
      <button type="submit">Generate Today's Digest</button>
    </form>
    {error_block}
  </div>
</body>
</html>"""


def _generate_in_background():
    _state["running"] = True
    _state["error"] = None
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
            _state["error"] = "No relevant KYC/KYB articles found today."
            return

        analysis = analyze_articles(articles)
        _state["html"] = render_html(articles, analysis, date.today())
        _state["generated_at"] = datetime.now(tz=timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        logger.info("Digest generated successfully")
    except Exception as exc:
        logger.error("Digest generation failed: %s", exc)
        _state["error"] = str(exc)
    finally:
        _state["running"] = False


@app.route("/")
def index():
    if _state["running"]:
        return _LOADING_PAGE, 200

    if _state["html"]:
        return _state["html"], 200

    error_block = ""
    if _state["error"]:
        error_block = f'<p class="err">Error: {_state["error"]}</p>'
    return _HOME_PAGE.format(error_block=error_block), 200


@app.route("/generate", methods=["POST"])
def generate():
    if not _state["running"]:
        if not ANTHROPIC_API_KEY:
            _state["error"] = "ANTHROPIC_API_KEY is not set."
            return redirect(url_for("index"))
        t = threading.Thread(target=_generate_in_background, daemon=True)
        t.start()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "ok", "generated_at": _state["generated_at"]}, 200


if __name__ == "__main__":
    app.run(debug=False, port=5000)
