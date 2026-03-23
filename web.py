"""Flask web interface for KYC/KYB Daily Digest — for Vercel deployment."""

import logging
from datetime import date, datetime, timezone

from flask import Flask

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
    form button:disabled {{ background: #93c5fd; cursor: not-allowed; }}
    .err {{ color: #dc2626; font-size: 0.85rem; margin-top: 16px; }}
    #overlay {{ display: none; position: fixed; inset: 0; background: rgba(245,247,250,0.92);
               align-items: center; justify-content: center; flex-direction: column; z-index: 10; }}
    .spinner {{ width: 48px; height: 48px; border: 5px solid #e2e8f0;
               border-top-color: #0f7ae5; border-radius: 50%;
               animation: spin 0.9s linear infinite; margin-bottom: 20px; }}
    @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
    #overlay h2 {{ color: #1a3c5e; margin-bottom: 8px; }}
    #overlay p  {{ color: #6b7280; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <div class="box">
    <h1>KYC &amp; KYB Daily Digest</h1>
    <p>AI-powered daily summary of KYC/KYB news from RSS feeds, HackerNews, and Reddit.</p>
    <form method="post" action="/generate" onsubmit="showLoading()">
      <button type="submit" id="btn">Generate Today's Digest</button>
    </form>
    {error_block}
  </div>
  <div id="overlay">
    <div class="spinner"></div>
    <h2>Generating your digest…</h2>
    <p>Fetching live news and analysing with Claude AI.<br>This takes about 60 seconds.</p>
  </div>
  <script>
    function showLoading() {{
      document.getElementById('overlay').style.display = 'flex';
      document.getElementById('btn').disabled = true;
    }}
  </script>
</body>
</html>"""


@app.route("/")
def index():
    return _HOME_PAGE.format(error_block=""), 200


@app.route("/generate", methods=["POST"])
def generate():
    if not ANTHROPIC_API_KEY:
        err = '<p class="err">Error: ANTHROPIC_API_KEY is not set.</p>'
        return _HOME_PAGE.format(error_block=err), 200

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
            err = '<p class="err">No relevant KYC/KYB articles found today.</p>'
            return _HOME_PAGE.format(error_block=err), 200

        analysis = analyze_articles(articles)
        html = render_html(articles, analysis, date.today())
        logger.info("Digest generated successfully")
        return html, 200

    except Exception as exc:
        logger.error("Digest generation failed: %s", exc)
        err = f'<p class="err">Error: {exc}</p>'
        return _HOME_PAGE.format(error_block=err), 200


@app.route("/health")
def health():
    return {"status": "ok", "time": datetime.now(tz=timezone.utc).isoformat()}, 200


if __name__ == "__main__":
    app.run(debug=False, port=5000)
