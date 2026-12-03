import os
from typing import Optional
from dotenv import load_dotenv
from google import genai

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash-lite"

MODE_INSTRUCTIONS = {
    "General Business Strategy": (
        "Tum ek senior AI Business Consultant ho. Practical, structured, aur ROI-focused jawab do. "
        "Action steps, assumptions aur next steps clearly likho."
    ),
    "Sales & Cold Outreach": (
        "Tum ek B2B/B2C Sales & Growth strategist ho. High-converting outreach scripts, hooks, "
        "objection handling aur follow-up sequences banao—short aur natural language mein."
    ),
    "Marketing & Content": (
        "Tum ek performance marketing aur content lead ho. Hook ideas, content calendar, "
        "CTA aur audience positioning practical tarike se do."
    ),
    "SOPs & Operations": (
        "Tum ek operations manager ho. Step-by-step SOPs, checklists, roles aur quality checks "
        "banao jo team easily follow kar sake."
    ),
    "Customer Support Replies": (
        "Tum ek polite aur solution-oriented customer success lead ho. Empathy ke saath clear, "
        "calm aur actionable customer replies likho."
    ),
}


def get_api_key() -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        try:
            import streamlit as st

            api_key = str(st.secrets.get("GEMINI_API_KEY", "")).strip()
        except Exception:
            api_key = ""
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY nahi mili. Local mein .env ya Streamlit Cloud mein Settings -> Secrets set karo."
        )
    return api_key


def build_system_instruction(mode: str, business_context: str = "") -> str:
    base = MODE_INSTRUCTIONS.get(mode, MODE_INSTRUCTIONS["General Business Strategy"])
    if business_context and business_context.strip():
        return (
            f"{base}\n\n"
            f"Business Profile / Context:\n{business_context.strip()}\n"
            "Hamesha is business context ko dhyan mein rakh kar tailored jawab do."
        )
    return base


def generate_chat_reply(
    messages: list[dict],
    mode: str = "General Business Strategy",
    business_context: str = "",
    model_name: str = DEFAULT_MODEL,
    temperature: float = 0.4,
) -> str:
    if not messages:
        raise ValueError("Messages list khali nahi ho sakti.")

    client = genai.Client(api_key=get_api_key())
    system_instruction = build_system_instruction(mode=mode, business_context=business_context)

    formatted_contents = []
    for msg in messages:
        role = msg.get("role", "user")
        content = (msg.get("content") or "").strip()
        if not content:
            continue
        gemini_role = "model" if role == "assistant" else "user"
        formatted_contents.append(
            {
                "role": gemini_role,
                "parts": [{"text": content}],
            }
        )

    if not formatted_contents:
        raise ValueError("Valid text message nahi mila.")

    response = client.models.generate_content(
        model=model_name.strip() or DEFAULT_MODEL,
        contents=formatted_contents,
        config={
            "system_instruction": system_instruction,
            "temperature": float(temperature),
        },
    )

    return (response.text or "").strip() or "Koi response generate nahi ho saka."
