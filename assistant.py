"""Unit and integration tests for Codenixia AI Business Automation Assistant."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from automation import (
    detect_lead_intent,
    extract_contact_details,
    get_email_logs,
    score_lead_priority,
    send_email_notification,
    validate_lead_input,
)
from codenixia_data import build_knowledge_context, find_matching_courses, get_course_names
from database import (
    get_all_leads,
    get_chat_activity_count,
    get_chat_intent_counts,
    get_leads_by_course,
    get_leads_count,
    init_db,
    log_chat_message,
    save_lead,
    update_lead_status,
)
from llm_service import generate_assistant_reply


def test_knowledge_base_has_all_seven_courses() -> None:
    expected = {
        "Data Science",
        "Data Analytics",
        "AI/ML",
        "Cloud",
        "DevOps",
        "Linux",
        "Cybersecurity",
    }
    assert set(get_course_names()) == expected


def test_course_matching_and_word_boundaries() -> None:
    matches = find_matching_courses("Tell me about DevOps and AI/ML fees")
    matched_names = {c["name"] for c in matches}
    assert "DevOps" in matched_names
    assert "AI/ML" in matched_names

    # "ai" should not falsely match "email" or "details"
    assert find_matching_courses("Please share email details") == []
    assert "AI/ML" in build_knowledge_context("AI/ML syllabus")


def test_lead_validation_and_priority_scoring() -> None:
    ok, errors, phone = validate_lead_input(
        "Aarav Kulkarni", "+91 98765-43210", "aarav@example.com", "Data Science"
    )
    assert ok is True
    assert errors == []
    assert phone == "9876543210"

    bad_ok, bad_errors, _ = validate_lead_input("A", "12345", "not-an-email", "")
    assert bad_ok is False
    assert len(bad_errors) == 4

    assert score_lead_priority("AI/ML", "Need weekend batch fees and EMI details") == "High"
    assert score_lead_priority("AI/ML", "Interested") == "Warm"
    assert score_lead_priority("AI/ML", "") == "Standard"

    extracted = extract_contact_details(
        "I want to join AI/ML, call me on +91 98765-43210 or email rahul.dev@gmail.com"
    )
    assert extracted["phone"] == "9876543210"
    assert extracted["email"] == "rahul.dev@gmail.com"


def test_sqlite_crm_and_csv_storage_workflow(tmp_path: Path) -> None:
    db_path = tmp_path / "test_leads.db"
    csv_path = tmp_path / "test_chat.csv"
    log_path = tmp_path / "test_emails.txt"

    init_db(db_path)
    lead_id = save_lead(
        name="Priya Nair",
        phone="9876543210",
        email="priya@example.com",
        course="AI/ML",
        message="Weekend batch please",
        priority="High",
        status="New",
        db_path=db_path,
    )
    assert lead_id == 1
    assert get_leads_count(db_path) == 1

    assert update_lead_status(lead_id, "Contacted", db_path=db_path) is True
    leads_df = get_all_leads(db_path)
    assert leads_df.iloc[0]["name"] == "Priya Nair"
    assert leads_df.iloc[0]["priority"] == "High"
    assert leads_df.iloc[0]["status"] == "Contacted"

    grouped_df = get_leads_by_course(db_path)
    assert int(grouped_df.iloc[0]["lead_count"]) == 1

    notif = send_email_notification(
        name="Priya Nair",
        phone="9876543210",
        email="priya@example.com",
        course="AI/ML",
        message="Weekend batch please",
        lead_id=lead_id,
        priority="High",
        log_path=log_path,
    )
    assert notif["status"] == "sent"
    assert "Priya Nair" in get_email_logs(log_path)

    log_chat_message("user", "Tell me about AI/ML", intent="general", csv_path=csv_path)
    log_chat_message("assistant", "AI/ML is 6 Months.", intent="general", csv_path=csv_path)
    log_chat_message("user", "I want to join AI/ML", intent="enrollment_interest", csv_path=csv_path)
    assert get_chat_activity_count(csv_path) == 3

    intents_df = get_chat_intent_counts(csv_path)
    assert set(intents_df["intent"]) == {"general", "enrollment_interest"}


def test_intent_detection_and_kb_fallback(monkeypatch) -> None:
    assert detect_lead_intent("How do I submit a lead?") == "lead_keyword"
    assert detect_lead_intent("I want to join Cloud") == "enrollment_interest"
    assert detect_lead_intent("What is the Linux syllabus?") == "general"

    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    res = generate_assistant_reply("What is the fee for Cybersecurity?", api_key="")
    assert res["source"] == "knowledge_base"
    assert "Cybersecurity" in res["matched_courses"]
    assert "INR 42,000" in res["reply"]

