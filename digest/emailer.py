"""Optional email delivery for KYC/KYB Daily Digest."""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import date
from typing import Optional

from config import SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, DIGEST_RECIPIENTS

logger = logging.getLogger(__name__)


def send_digest_email(
    html_content: str,
    text_content: str,
    digest_date: Optional[date] = None,
    recipients: Optional[list[str]] = None,
) -> bool:
    """Send the daily digest via email. Returns True on success."""
    if not SMTP_USER or not SMTP_PASSWORD:
        logger.warning("Email not configured (SMTP_USER/SMTP_PASSWORD missing). Skipping.")
        return False

    recipients = recipients or DIGEST_RECIPIENTS
    if not recipients:
        logger.warning("No email recipients configured. Skipping.")
        return False

    if digest_date is None:
        digest_date = date.today()

    subject = f"KYC/KYB Daily Digest — {digest_date.strftime('%B %d, %Y')}"

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = SMTP_USER
    msg["To"] = ", ".join(recipients)

    msg.attach(MIMEText(text_content, "plain", "utf-8"))
    msg.attach(MIMEText(html_content, "html", "utf-8"))

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.sendmail(SMTP_USER, recipients, msg.as_string())
        logger.info("Digest emailed to: %s", ", ".join(recipients))
        return True
    except Exception as exc:
        logger.error("Failed to send email: %s", exc)
        return False
