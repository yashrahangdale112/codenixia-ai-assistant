"""Gemini AI integration grounded in Codenixia's local course knowledge base."""

from __future__ import annotations

import os
from typing import Any

from automation import detect_lead_intent
from codenixia_data import (
    COMPANY_INFO,
    build_knowledge_context,
    find_matching_courses,
    format_course_details,
    get_course_names,
)

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
FALLBACK_MODELS = (
    "gemini-3.8-flash",
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
)

# Cached list of models the current API key can actually use (per process).
_MODEL_DISCOVERY_CACHE: list[str] | None = None


def _discover_models(client: Any) -> list[str]:
    """Discover real model names available to this API key via models.list()."""
    global _MODEL_DISCOVERY_CACHE
    if _MODEL_DISCOVERY_CACHE is not None:
        return _MODEL_DISCOVERY_CACHE

    discovered: list[str] = []
    try:
        for model in client.models.list():
            name = str(getattr(model, "name", "") or "").split("/")[-1]
            if not name:
                continue
            actions = getattr(model, "supported_actions", None) or getattr(
                model, "supported_generation_methods", None
            )
            if actions and "generateContent" not in actions:
                continue
            discovered.append(name)
    except Exception:
        discovered = []

    _MODEL_DISCOVERY_CACHE = discovered
    return discovered


def _candidate_models(client: Any, model_name: str) -> list[str]:
    """Build the model retry chain: configured first, then key-valid models."""
    preferred = [model_name] + [m for m in FALLBACK_MODELS if m != model_name]
    discovered = [m for m in _discover_models(client) if m not in preferred]
    flash_first = [m for m in discovered if "flash" in m]
    rest = [m for m in discovered if "flash" not in m]
    return preferred + flash_first + rest


def _build_system_instruction(knowledge_context: str, intent: str) -> str:
    """Create system instructions grounding Gemini in Codenixia data and lead rules."""
    intent_rule = ""
    if intent == "lead_keyword":
        intent_rule = (
            "The user mentioned 'lead'. Explicitly suggest that they fill out the "
            "'Lead Form' tab so our admissions team can follow up quickly."
        )
    elif intent == "enrollment_interest":
        intent_rule = (
            "The user wants to join or enroll. Warmly ask for their Full Name, "
            "10-digit Phone Number, and Interested Course, and mention they can also "
            "submit their details directly in the 'Lead Form' tab."
        )

    return (
        f"You are the official AI Business Assistant for {COMPANY_INFO['name']} "
        f"({COMPANY_INFO['location']}, {COMPANY_INFO['website']}).\n"
        "Use the verified Codenixia Knowledge Base below as your primary source of truth "
        "for course names, durations, fees, syllabus topics, and career outcomes. "
        "Never invent course fees or durations outside this knowledge base.\n"
        "Keep answers concise, friendly, and well-structured with bullet points.\n"
        f"{intent_rule}\n\n"
        "=== CODENIXIA KNOWLEDGE BASE ===\n"
        f"{knowledge_context}"
    ).strip()


def _format_recent_history(chat_history: list[dict[str, str]], limit: int = 6) -> str:
    """Format recent user/assistant turns into plain text context."""
    recent = chat_history[-limit:] if chat_history else []
    lines = []
    for msg in recent:
        role_label = "User" if msg.get("role") == "user" else "Assistant"
        content = msg.get("content", "").strip()
        if content:
            lines.append(f"{role_label}: {content}")
    return "\n".join(lines)


def _fallback_response(
    user_query: str,
    matched_courses: list[dict[str, Any]],
    intent: str,
    reason: str | None = None,
) -> str:
    """Generate a deterministic knowledge-base reply when Gemini is unavailable."""
    parts: list[str] = []

    if matched_courses:
        parts.append("Here are the details from the **Codenixia Course Knowledge Base**:\n")
        for course in matched_courses:
            parts.append(format_course_details(course))
    elif intent in {"lead_keyword", "enrollment_interest"}:
        parts.append(
            "Great to hear you're interested in joining **Codenixia**! "
            "Please share your **Full Name**, **10-digit Phone Number**, and **Interested Course**, "
            "or head over to the **Lead Form** tab to submit your inquiry directly."
        )
    else:
        course_list = ", ".join(get_course_names())
        parts.append(
            f"Welcome to **{COMPANY_INFO['name']}** ({COMPANY_INFO['location']})! "
            f"We offer industry-ready programs in: **{course_list}**.\n\n"
            "Ask me about any course's duration, fees, syllabus, or career paths—or open the "
            "**Lead Form** tab to request a callback from our counselors."
        )

    if intent == "enrollment_interest" and matched_courses:
        parts.append(
            "\nTo get started with enrollment, please share your **Full Name**, "
            "**10-digit Phone Number**, and **Interested Course**, or fill out the **Lead Form** tab."
        )
    elif intent == "lead_keyword" and matched_courses:
        parts.append(
            "\nTip: You can submit your details directly in the **Lead Form** tab so our team reaches out!"
        )

    if reason:
        parts.append(f"\n*(Answered from local Codenixia Knowledge Base — {reason})*")

    return "\n\n".join(parts)


def generate_assistant_reply(
    user_query: str,
    chat_history: list[dict[str, str]] | None = None,
    api_key: str | None = None,
    model_name: str = DEFAULT_MODEL,
) -> dict[str, Any]:
    """Answer user query using Codenixia knowledge base first, then Gemini API."""
    intent = detect_lead_intent(user_query)
    matched_courses = find_matching_courses(user_query)
    knowledge_context = build_knowledge_context(user_query)

    resolved_key = (api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not resolved_key:
        return {
            "reply": _fallback_response(
                user_query,
                matched_courses,
                intent,
                reason="Gemini API key not configured yet",
            ),
            "source": "knowledge_base",
            "intent": intent,
            "matched_courses": [c["name"] for c in matched_courses],
            "error": None,
        }

    system_instruction = _build_system_instruction(knowledge_context, intent)
    history_block = _format_recent_history(chat_history or [])
    prompt = (
        f"Recent conversation:\n{history_block}\n\n"
        f"Latest User Question: {user_query}"
        if history_block
        else user_query
    )

    try:
        from google import genai
        from google.genai import types

        client = genai.Client(api_key=resolved_key)
        candidate_models = _candidate_models(client, model_name)
        last_error: Exception | None = None
        reply_text = ""

        for candidate in candidate_models:
            try:
                response = client.models.generate_content(
                    model=candidate,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        temperature=0.4,
                    ),
                )
                reply_text = (response.text or "").strip()
                if reply_text:
                    break
            except Exception as model_exc:
                last_error = model_exc

        if not reply_text:
            raise last_error or ValueError("Empty response from Gemini API.")

        return {
            "reply": reply_text,
            "source": "gemini",
            "intent": intent,
            "matched_courses": [c["name"] for c in matched_courses],
            "error": None,
        }
    except Exception as exc:
        return {
            "reply": _fallback_response(
                user_query,
                matched_courses,
                intent,
                reason=f"Gemini API fallback active — {str(exc)[:140]}",
            ),
            "source": "knowledge_base",
            "intent": intent,
            "matched_courses": [c["name"] for c in matched_courses],
            "error": str(exc),
        }

