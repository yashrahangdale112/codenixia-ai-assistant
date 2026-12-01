"""Validation, intent detection, lead scoring, and email notification automation workflows."""

from __future__ import annotations

import os
import re
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_EMAIL_LOG = BASE_DIR / "emails_log.txt"

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
INLINE_EMAIL_REGEX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
INLINE_PHONE_REGEX = re.compile(r"(?:\+?91[\s\-]?)?([6-9]\d{9}|\d{10})")

ENROLLMENT_PHRASES = (
    "i want to join",
    "want to join",
    "join course",
    "enroll",
    "admission",
    "register",
    "sign up",
    "interested in joining",
    "apply for",
)

HIGH_INTENT_KEYWORDS = (
    "immediately",
    "urgent",
    "today",
    "this week",
    "weekend",
    "fees",
    "emi",
    "batch",
    "placement",
    "join",
    "callback",
    "call me",
)


def normalize_phone(phone: str) -> str:
    """Strip common formatting characters and leading +91 country code if present."""
    digits = re.sub(r"[\s\-().]", "", phone.strip())
    if digits.startswith("+91") and len(digits) == 13:
        digits = digits[3:]
    elif digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]
    return digits


def validate_lead_input(
    name: str,
    phone: str,
    email: str,
    course: str,
) -> tuple[bool, list[str], str]:
    """Validate lead form fields. Returns (is_valid, errors, cleaned_phone)."""
    errors: list[str] = []

    if not name or len(name.strip()) < 2:
        errors.append("Full Name must be at least 2 characters.")

    cleaned_phone = normalize_phone(phone or "")
    if not re.fullmatch(r"\d{10}", cleaned_phone):
        errors.append("Phone number must be a valid 10-digit number.")

    cleaned_email = (email or "").strip()
    if not EMAIL_REGEX.fullmatch(cleaned_email):
        errors.append("Please enter a valid email address (e.g., name@example.com).")

    if not course or not course.strip():
        errors.append("Please select an interested course.")

    return len(errors) == 0, errors, cleaned_phone


def detect_lead_intent(text: str) -> str:
    """Classify user chat message intent for workflow automation."""
    normalized = (text or "").lower().strip()
    if not normalized:
        return "general"

    if re.search(r"\blead\b", normalized):
        return "lead_keyword"

    if any(phrase in normalized for phrase in ENROLLMENT_PHRASES):
        return "enrollment_interest"

    return "general"


def extract_contact_details(text: str) -> dict[str, str]:
    """Extract optional email and 10-digit phone number from free-form chat text."""
    raw = text or ""
    email_match = INLINE_EMAIL_REGEX.search(raw)
    cleaned_for_phone = re.sub(r"[\s\-()]", "", raw)
    phone_match = INLINE_PHONE_REGEX.search(cleaned_for_phone)
    return {
        "email": email_match.group(0) if email_match else "",
        "phone": phone_match.group(1) if phone_match else "",
    }


def score_lead_priority(course: str, message: str = "") -> str:
    """Assign automated lead priority (High, Warm, Standard) from inquiry details."""
    normalized = (message or "").lower().strip()
    if any(kw in normalized for kw in HIGH_INTENT_KEYWORDS) or len(normalized) >= 40:
        return "High"
    if course and normalized:
        return "Warm"
    return "Standard"


def _try_send_smtp(subject: str, body: str, recipient: str) -> bool:
    """Attempt real SMTP delivery only when full SMTP credentials are configured."""
    smtp_host = os.getenv("SMTP_HOST", "").strip()
    smtp_user = os.getenv("SMTP_USER", "").strip()
    smtp_pass = os.getenv("SMTP_PASS", "").strip()
    if not (smtp_host and smtp_user and smtp_pass):
        return False

    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = smtp_user
    msg["To"] = recipient
    msg.set_content(body)

    with smtplib.SMTP(smtp_host, smtp_port, timeout=10) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
    return True


def send_email_notification(
    name: str,
    phone: str,
    email: str,
    course: str,
    message: str = "",
    lead_id: int | None = None,
    priority: str = "Warm",
    log_path: Path | str = DEFAULT_EMAIL_LOG,
) -> dict[str, Any]:
    """Log lead email notification to emails_log.txt (and send SMTP if configured)."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    recipient = os.getenv("ADMIN_NOTIFICATION_EMAIL", "admissions@codenixia.com")
    lead_ref = f"#{lead_id}" if lead_id is not None else "N/A"
    subject = f"[Codenixia Lead {lead_ref} | {priority}] New Inquiry for {course} - {name}"

    body = (
        f"Timestamp : {timestamp}\n"
        f"Lead ID   : {lead_ref}\n"
        f"Priority  : {priority}\n"
        f"To        : {recipient}\n"
        f"Subject   : {subject}\n"
        f"Candidate : {name}\n"
        f"Phone     : {phone}\n"
        f"Email     : {email}\n"
        f"Course    : {course}\n"
        f"Message   : {message.strip() or 'N/A'}\n"
        f"Auto-Reply: Thank you {name}! Our Codenixia counseling team will contact you shortly.\n"
    )

    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    separator = "-" * 60
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{separator}\n{body}")

    mode = "simulated_log"
    try:
        if _try_send_smtp(subject, body, recipient):
            mode = "smtp_and_log"
    except Exception:
        mode = "simulated_log"

    return {
        "status": "sent",
        "mode": mode,
        "timestamp": timestamp,
        "recipient": recipient,
        "subject": subject,
        "priority": priority,
        "log_file": str(path),
    }



def get_email_logs(log_path: Path | str = DEFAULT_EMAIL_LOG) -> str:
    """Return contents of emails_log.txt, or empty string if no logs exist yet."""
    path = Path(log_path)
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")
