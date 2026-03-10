"""Configuration for KYC/KYB Daily Digest."""

import os
from dotenv import load_dotenv

load_dotenv()

# --- API Keys ---
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
NEWS_API_KEY = os.getenv("NEWS_API_KEY", "")

# --- Output ---
OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./digests")

# --- Email ---
SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
DIGEST_RECIPIENTS = [
    r.strip()
    for r in os.getenv("DIGEST_RECIPIENTS", "").split(",")
    if r.strip()
]

# --- KYC/KYB Keywords for filtering ---
PRIMARY_KEYWORDS = [
    "kyc", "know your customer", "know-your-customer",
    "kyb", "know your business", "know-your-business",
]

SECONDARY_KEYWORDS = [
    "identity verification", "id verification", "identity check",
    "aml", "anti-money laundering", "anti money laundering",
    "customer due diligence", "cdd", "enhanced due diligence", "edd",
    "onboarding compliance", "regulatory compliance", "fintech compliance",
    "fraud detection", "fraud prevention",
    "digital identity", "biometric verification", "liveness detection",
    "document verification", "passport verification",
    "sanctions screening", "watchlist screening", "pep screening",
    "beneficial ownership", "ultimate beneficial owner", "ubo",
    "financial crime", "money laundering",
    "regtech", "compliance technology",
    "fincen", "fatf", "amld", "bank secrecy act", "bsa",
]

ALL_KEYWORDS = PRIMARY_KEYWORDS + SECONDARY_KEYWORDS

# --- RSS Feeds ---
RSS_FEEDS = [
    # Fintech & Banking
    {
        "name": "Finextra",
        "url": "https://www.finextra.com/rss/headlines.aspx",
        "category": "fintech",
    },
    {
        "name": "PYMNTS",
        "url": "https://www.pymnts.com/feed/",
        "category": "fintech",
    },
    {
        "name": "Fintech Futures",
        "url": "https://www.fintechfutures.com/feed/",
        "category": "fintech",
    },
    {
        "name": "The Financial Brand",
        "url": "https://thefinancialbrand.com/feed/",
        "category": "banking",
    },
    {
        "name": "Banking Technology",
        "url": "https://www.bankingtech.com/feed/",
        "category": "banking",
    },
    # Compliance & Regulation
    {
        "name": "Compliance Week",
        "url": "https://www.complianceweek.com/rss/news",
        "category": "compliance",
    },
    {
        "name": "Thomson Reuters Regulatory",
        "url": "https://www.thomsonreuters.com/en/press-releases.rss",
        "category": "regulation",
    },
    # Identity & Fraud
    {
        "name": "Biometric Update",
        "url": "https://www.biometricupdate.com/feed",
        "category": "identity",
    },
    {
        "name": "FindBiometrics",
        "url": "https://www.findbiometrics.com/feed/",
        "category": "identity",
    },
    # Crypto (often covers KYC)
    {
        "name": "CoinTelegraph",
        "url": "https://cointelegraph.com/rss",
        "category": "crypto",
    },
    # Tech news
    {
        "name": "TechCrunch Fintech",
        "url": "https://techcrunch.com/category/fintech/feed/",
        "category": "tech",
    },
]

# --- Reddit Subreddits ---
REDDIT_SUBREDDITS = [
    "fintech",
    "compliance",
    "antifraud",
    "banking",
    "RegTech",
    "cryptocurrency",
    "netsec",
]

# --- HackerNews Search Terms ---
HACKERNEWS_QUERIES = [
    "KYC",
    "identity verification",
    "AML compliance",
    "fintech compliance",
]

# --- Claude Model ---
CLAUDE_MODEL = "claude-opus-4-6"

# --- Digest settings ---
MAX_ARTICLES_PER_SOURCE = 20
MAX_ARTICLES_FOR_DIGEST = 50
MIN_RELEVANCE_SCORE = 1  # at least 1 keyword match
