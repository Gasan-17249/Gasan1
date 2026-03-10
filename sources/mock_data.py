"""Realistic mock KYC/KYB articles for testing the full pipeline without internet access."""

from datetime import datetime, timezone, timedelta
from sources.base import Article


def _ago(hours: int) -> datetime:
    return datetime.now(tz=timezone.utc) - timedelta(hours=hours)


MOCK_ARTICLES = [
    Article(
        title="EU AML Authority Issues First Binding KYC Guidelines for Crypto Asset Service Providers",
        url="https://www.finextra.com/newsarticle/fake/eu-aml-kyc-crypto-guidelines",
        source="Finextra",
        source_category="fintech",
        published_at=_ago(3),
        summary=(
            "The European Union's new Anti-Money Laundering Authority (AMLA) has published its inaugural "
            "binding technical standards for KYC procedures applicable to crypto asset service providers (CASPs). "
            "The guidance mandates enhanced due diligence for transactions above €1,000, introduces new beneficial "
            "ownership disclosure requirements, and sets a 30-day implementation deadline for in-scope firms."
        ),
    ),
    Article(
        title="Onfido Launches Passive Liveness Detection to Cut KYC Drop-Off Rates by 40%",
        url="https://www.biometricupdate.com/fake/onfido-passive-liveness",
        source="Biometric Update",
        source_category="identity",
        published_at=_ago(6),
        summary=(
            "Onfido announced its next-generation passive liveness detection technology that eliminates "
            "active user challenges during onboarding. Early adopters report a 40% reduction in KYC "
            "abandonment rates. The system uses a single selfie frame and on-device AI to detect spoofing "
            "attacks, achieving ISO 30107-3 Level 2 compliance."
        ),
    ),
    Article(
        title="FinCEN Proposes New Beneficial Ownership Reporting Rule Affecting 32 Million US Businesses",
        url="https://www.complianceweek.com/fake/fincen-beneficial-ownership-rule",
        source="Compliance Week",
        source_category="compliance",
        published_at=_ago(8),
        summary=(
            "The Financial Crimes Enforcement Network has proposed amendments to the Corporate Transparency Act "
            "reporting requirements. The updated rule would require approximately 32 million US businesses to "
            "disclose ultimate beneficial owners (UBOs) with government-issued ID within 30 days of formation. "
            "Non-compliance penalties increase to $591 per day under the new proposal."
        ),
    ),
    Article(
        title="Stripe Identity Expands to 30 New Markets with Real-Time Document Verification",
        url="https://techcrunch.com/fake/stripe-identity-expansion",
        source="TechCrunch Fintech",
        source_category="tech",
        published_at=_ago(10),
        summary=(
            "Stripe Identity, the company's KYC verification product, is expanding to 30 additional countries "
            "including Brazil, India, and Nigeria. The service uses ML-based document authentication and "
            "biometric matching, returning a verification decision in under 8 seconds. Pricing is $1.50 per "
            "successful verification, with volume discounts for fintech platforms processing over 10,000 checks monthly."
        ),
    ),
    Article(
        title="Monzo Fined £21M by FCA for AML and KYC Control Failures",
        url="https://www.finextra.com/fake/monzo-fca-fine-aml",
        source="Finextra",
        source_category="fintech",
        published_at=_ago(12),
        summary=(
            "The UK Financial Conduct Authority has fined neobank Monzo £21 million for serious failings in "
            "its anti-money laundering controls. The FCA found that Monzo onboarded high-risk customers without "
            "adequate KYC checks between 2018 and 2021, and failed to file Suspicious Activity Reports in a "
            "timely manner. Monzo has committed to a remediation programme overseen by a skilled person."
        ),
    ),
    Article(
        title="FATF Grey-Lists Nigeria and South Africa: KYB Impact for Cross-Border Payments",
        url="https://www.pymnts.com/fake/fatf-greylist-nigeria-south-africa",
        source="PYMNTS",
        source_category="fintech",
        published_at=_ago(14),
        summary=(
            "The Financial Action Task Force has added Nigeria and South Africa to its grey list of jurisdictions "
            "under increased monitoring. Compliance experts warn that businesses with KYB exposure to these "
            "markets must now apply enhanced due diligence, including source-of-funds verification and senior "
            "management sign-off on new business relationships. Several global banks have already tightened "
            "correspondent banking relationships in response."
        ),
    ),
    Article(
        title="Sardine Raises $70M Series C to Build Unified Fraud + KYC Platform for Fintechs",
        url="https://techcrunch.com/fake/sardine-70m-series-c",
        source="TechCrunch Fintech",
        source_category="tech",
        published_at=_ago(16),
        summary=(
            "Fraud and compliance startup Sardine has closed a $70M Series C led by Andreessen Horowitz. "
            "The company combines device intelligence, behaviour biometrics, and KYC orchestration into a "
            "single API. CEO Soups Ranjan said the funding will accelerate expansion into KYB verification "
            "for business accounts, a segment where manual review still dominates. Customers include Brex, "
            "Cross River Bank, and several crypto exchanges."
        ),
    ),
    Article(
        title="How AI is Transforming Adverse Media Screening in KYC Workflows",
        url="https://www.fintechfutures.com/fake/ai-adverse-media-screening",
        source="Fintech Futures",
        source_category="fintech",
        published_at=_ago(18),
        summary=(
            "Traditional adverse media checks rely on keyword matching against news databases, producing high "
            "false-positive rates that slow KYC reviews. New LLM-based approaches can contextualise news "
            "articles, distinguish between namesakes, and assess severity — reducing false positives by up to "
            "70% while improving true-positive detection. Several RegTech vendors including ComplyAdvantage "
            "and Quantexa have launched AI-native adverse media products in the past quarter."
        ),
    ),
    Article(
        title="Reserve Bank of India Mandates Video KYC for All New Bank Account Openings",
        url="https://www.bankingtech.com/fake/rbi-video-kyc-mandate",
        source="Banking Technology",
        source_category="banking",
        published_at=_ago(20),
        summary=(
            "India's central bank has issued a circular requiring all scheduled commercial banks to implement "
            "video-based KYC (V-CIP) for new retail account openings by Q3 2025. The RBI directive includes "
            "technical specifications for liveness detection, secure video storage for audit purposes, and "
            "accessibility requirements for customers in low-bandwidth regions. Existing accounts must be "
            "re-verified under V-CIP within 18 months."
        ),
    ),
    Article(
        title="Open Banking + KYB: How Real-Time Bank Data is Replacing Document-Heavy Onboarding",
        url="https://www.fintechfutures.com/fake/open-banking-kyb",
        source="Fintech Futures",
        source_category="fintech",
        published_at=_ago(22),
        summary=(
            "Business lenders and B2B fintechs are increasingly using open banking APIs to verify company "
            "financials directly, replacing the manual collection of bank statements, filed accounts, and "
            "management accounts that typically adds 5-7 days to KYB onboarding. Providers such as Codat, "
            "Railsr, and TrueLayer report 60-80% reductions in time-to-onboard when open banking data is "
            "integrated into KYB flows."
        ),
    ),
    Article(
        title="r/fintech: Best KYC vendors for a seed-stage neobank? (discussion)",
        url="https://www.reddit.com/r/fintech/comments/fake_kyc_vendors",
        source="r/fintech",
        source_category="community",
        published_at=_ago(5),
        summary=(
            "Community discussion on KYC vendor selection for early-stage fintechs. Top recommendations include "
            "Persona, Jumio, and Sumsub for document + selfie flows, with Sardine mentioned for fraud-first "
            "use cases. Key themes: pricing transparency, sandbox quality, and support for global document types."
        ),
    ),
    Article(
        title="Jumio Report: 68% of Financial Institutions Plan to Increase KYC Tech Spend in 2025",
        url="https://www.findbiometrics.com/fake/jumio-kyc-spend-report",
        source="FindBiometrics",
        source_category="identity",
        published_at=_ago(11),
        summary=(
            "Jumio's annual State of AI in Identity Verification report surveyed 600 financial services "
            "leaders globally. Key findings: 68% plan to increase KYC technology investment in 2025, with "
            "AI-powered document verification and biometrics as the top priorities. 54% cite regulatory "
            "pressure as the primary driver; 41% cite customer experience improvement. The report also "
            "highlights growing demand for reusable digital identity credentials."
        ),
    ),
    Article(
        title="HN: Show HN – Open-source KYC orchestration engine with pluggable vendor adapters",
        url="https://news.ycombinator.com/item?id=fake_kyc_oss",
        source="HackerNews",
        source_category="tech",
        published_at=_ago(7),
        summary=(
            "A developer has open-sourced a KYC orchestration layer that abstracts over Persona, Onfido, "
            "Jumio, and Stripe Identity via a unified API. The project handles vendor fallback, decision "
            "logging, and webhook normalisation. Gaining traction in comments with several fintech engineers "
            "noting the pain of vendor lock-in in KYC stacks."
        ),
    ),
]
