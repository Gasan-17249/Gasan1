# KYC/KYB Daily Digest

An AI-powered news aggregator that scans the internet for KYC (Know Your Customer) and KYB (Know Your Business) related mentions and produces a daily digest using Claude.

## Features

- **Multi-source scanning**: RSS feeds, HackerNews, Reddit, and optionally NewsAPI
- **Smart filtering**: Keyword-based relevance scoring with 30+ KYC/KYB terms
- **AI-powered analysis**: Claude categorizes, summarizes, and highlights key themes
- **Beautiful output**: HTML digest + plain-text version
- **Daily scheduling**: Built-in scheduler for automated daily runs
- **Email delivery**: Optional SMTP-based delivery

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure

```bash
cp .env.example .env
# Edit .env and add your ANTHROPIC_API_KEY
```

### 3. Run

```bash
# Generate today's digest
python main.py

# Preview articles without calling Claude (free, no API key needed)
python main.py --dry-run

# Print plain text to terminal
python main.py --text-only

# Look back 48 hours
python main.py --hours 48

# Run every day at 08:00
python main.py --schedule --at 08:00
```

## Configuration

| Variable | Required | Description |
|---|---|---|
| `ANTHROPIC_API_KEY` | Yes | Anthropic API key for Claude |
| `NEWS_API_KEY` | No | NewsAPI.org key for broader coverage |
| `OUTPUT_DIR` | No | Where to save digests (default: `./digests`) |
| `SMTP_*` | No | Email delivery settings |
| `DIGEST_RECIPIENTS` | No | Comma-separated email recipients |

## Project Structure

```
├── main.py               # CLI entry point
├── config.py             # Keywords, RSS feeds, settings
├── sources/
│   ├── base.py           # Article data model
│   ├── rss_feeds.py      # RSS feed fetcher (20+ feeds)
│   ├── hackernews.py     # HackerNews Algolia API
│   ├── reddit.py         # Reddit JSON API (no auth)
│   └── newsapi.py        # NewsAPI (optional)
├── processor/
│   ├── filter.py         # Relevance scoring + deduplication
│   └── summarizer.py     # Claude API integration
├── digest/
│   ├── formatter.py      # HTML + plain text rendering
│   └── emailer.py        # SMTP email delivery
├── templates/
│   └── digest.html       # HTML digest template
├── requirements.txt
└── .env.example
```

## Sources Covered

**RSS Feeds**: Finextra, PYMNTS, Fintech Futures, The Financial Brand, Banking Technology, Compliance Week, Biometric Update, FindBiometrics, CoinTelegraph, TechCrunch Fintech

**HackerNews**: Searches for KYC, AML compliance, identity verification, fintech compliance

**Reddit**: r/fintech, r/compliance, r/antifraud, r/banking, r/RegTech, r/cryptocurrency

**NewsAPI** (optional): Comprehensive news search using KYC/KYB primary keywords

## Digest Structure

Each digest includes:
1. **Executive Summary** — Claude-generated 2-3 paragraph overview
2. **Key Themes** — Trending topics identified across all articles
3. **Top Stories** — 3-5 most important articles highlighted
4. **Regulatory Watch** — Regulatory changes, enforcement, new guidance
5. **Technology Spotlight** — Notable tech/product developments
6. **All Articles by Category** — Organized into 7 categories with importance ratings
