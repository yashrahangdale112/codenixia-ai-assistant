"""Main Streamlit application for the Codenixia AI Business Automation Assistant."""

from __future__ import annotations

import os
import re

import matplotlib.pyplot as plt
import streamlit as st
from dotenv import load_dotenv

from automation import (
    DEFAULT_EMAIL_LOG,
    extract_contact_details,
    get_email_logs,
    score_lead_priority,
    send_email_notification,
    validate_lead_input,
)
from codenixia_data import COMPANY_INFO, COURSES, get_course_names
from database import (
    DEFAULT_CHAT_CSV,
    DEFAULT_DB_PATH,
    LEAD_STATUSES,
    get_all_leads,
    get_chat_activity_count,
    get_chat_history,
    get_chat_intent_counts,
    get_leads_by_course,
    get_leads_count,
    init_db,
    log_chat_message,
    save_lead,
    update_lead_status,
)
from llm_service import DEFAULT_MODEL, generate_assistant_reply

load_dotenv()

NAV_SECTIONS = ("AI Chatbot", "Course Explorer", "Lead Form", "Admin Dashboard")

COURSE_TRACKS: dict[str, tuple[str, str]] = {
    "Data Science": ("DS-01", "Data & Modeling"),
    "Data Analytics": ("DA-02", "BI & Insights"),
    "AI/ML": ("AI-03", "GenAI & LLMs"),
    "Cloud": ("CL-04", "Cloud Infra"),
    "DevOps": ("DO-05", "CI/CD & K8s"),
    "Linux": ("LX-06", "Systems & Shell"),
    "Cybersecurity": ("CS-07", "SecOps & VAPT"),
}


def _inject_custom_css() -> None:
    """Inject Codenixia-branded Enterprise UI styling with 60-30-10 color discipline."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@500&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #0F172A;
        }
        h1, h2, h3, h4, .nx-display {
            font-family: 'Plus Jakarta Sans', sans-serif;
            letter-spacing: -0.02em;
            color: #0F172A;
        }
        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 0% 0%, rgba(29, 78, 216, 0.06), transparent 38%),
                radial-gradient(circle at 100% 0%, rgba(14, 165, 233, 0.05), transparent 36%),
                #F8FAFC;
        }
        [data-testid="stSidebar"] {
            background: #F1F5F9;
            border-right: 1px solid #E2E8F0;
        }
        .block-container {
            padding-top: 1.1rem;
            padding-bottom: 2.5rem;
            max-width: 1240px;
        }

        /* Official Codenixia Executive Brand Header */
        .nx-hero {
            position: relative;
            background:
                radial-gradient(circle at 92% 18%, rgba(56, 189, 248, 0.24), transparent 28%),
                linear-gradient(135deg, #0A2463 0%, #153E90 58%, #1D4ED8 100%);
            border-radius: 20px;
            padding: 1.55rem 1.85rem;
            margin-bottom: 1.05rem;
            color: #FFFFFF;
            box-shadow: 0 16px 36px rgba(10, 36, 99, 0.22);
            overflow: hidden;
        }
        .nx-hero-grid {
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 1.25rem;
        }
        .nx-brand-row {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            gap: 0.55rem;
            margin-bottom: 0.6rem;
        }
        .nx-brand-mark {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.76rem;
            font-weight: 800;
            letter-spacing: 0.12em;
            color: #0A2463;
            background: #FFFFFF;
            padding: 0.24rem 0.68rem;
            border-radius: 6px;
        }
        .nx-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.72rem;
            font-weight: 500;
            color: #E0F2FE;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(255, 255, 255, 0.28);
            padding: 0.22rem 0.7rem;
            border-radius: 999px;
        }
        .nx-status-online {
            color: #D1FAE5;
            background: rgba(16, 185, 129, 0.22);
            border-color: rgba(110, 231, 183, 0.45);
        }
        .nx-hero-title {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.95rem;
            font-weight: 800;
            margin: 0;
            color: #FFFFFF;
            line-height: 1.16;
        }
        .nx-hero-sub {
            color: #DBEAFE;
            font-size: 0.94rem;
            margin-top: 0.42rem;
            margin-bottom: 0.75rem;
        }
        .nx-tag-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.45rem;
        }
        .nx-tag {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.71rem;
            color: #EFF6FF;
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.22);
            padding: 0.2rem 0.6rem;
            border-radius: 7px;
        }
        .nx-pulse-box {
            display: grid;
            grid-template-columns: repeat(3, minmax(92px, 1fr));
            gap: 0.65rem;
            background: rgba(255, 255, 255, 0.12);
            border: 1px solid rgba(255, 255, 255, 0.24);
            backdrop-filter: blur(8px);
            border-radius: 14px;
            padding: 0.85rem 1rem;
        }
        .nx-pulse-item {
            text-align: center;
            padding: 0 0.35rem;
        }
        .nx-pulse-num {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.45rem;
            font-weight: 800;
            color: #FFFFFF;
        }
        .nx-pulse-lbl {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.67rem;
            color: #BFDBFE;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }

        /* KPI & Panel Cards */
        .nx-kpi {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 3px solid var(--accent, #1D4ED8);
            border-radius: 14px;
            padding: 0.95rem 1.1rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }
        .nx-kpi-lbl {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.71rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
        }
        .nx-kpi-val {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.8rem;
            font-weight: 800;
            color: #0F172A;
            margin: 0.2rem 0;
            line-height: 1.15;
        }
        .nx-kpi-note {
            font-size: 0.77rem;
            font-weight: 600;
            color: var(--accent, #1D4ED8);
        }

        /* Live Automation Pipeline Trace */
        .nx-pipeline {
            background: #FFFFFF;
            border: 1px solid #BFDBFE;
            border-radius: 14px;
            padding: 1rem 1.15rem;
            margin: 0.85rem 0;
            box-shadow: 0 6px 18px rgba(29, 78, 216, 0.07);
        }
        .nx-pipeline-title {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 0.92rem;
            font-weight: 700;
            color: #1E3A8A;
            margin-bottom: 0.65rem;
        }
        .nx-step-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(120px, 1fr));
            gap: 0.6rem;
        }
        .nx-step {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-left: 3px solid #059669;
            border-radius: 10px;
            padding: 0.55rem 0.7rem;
        }
        .nx-step-num {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.68rem;
            color: #059669;
            font-weight: 600;
        }
        .nx-step-txt {
            font-size: 0.82rem;
            font-weight: 600;
            color: #0F172A;
        }

        /* Funnel & Inspector Cards */
        .nx-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 1rem 1.15rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.04);
        }
        .nx-funnel-row {
            margin-bottom: 0.65rem;
        }
        .nx-funnel-meta {
            display: flex;
            justify-content: space-between;
            font-size: 0.82rem;
            font-weight: 600;
            color: #334155;
            margin-bottom: 0.25rem;
        }
        .nx-funnel-track {
            width: 100%;
            height: 8px;
            background: #F1F5F9;
            border-radius: 999px;
            overflow: hidden;
        }
        .nx-funnel-fill {
            height: 100%;
            border-radius: 999px;
        }

        /* Course Cards */
        .nx-course {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-top: 3px solid #1D4ED8;
            border-radius: 16px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.5rem;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
        }
        .nx-course-head {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.5rem 0.75rem;
            margin-bottom: 0.65rem;
        }
        .nx-course-title {
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 1.08rem;
            font-weight: 700;
            color: #0F172A;
        }
        .nx-track-code {
            font-family: 'JetBrains Mono', monospace;
            font-size: 0.71rem;
            font-weight: 600;
            color: #1D4ED8;
            background: #EFF6FF;
            border: 1px solid #BFDBFE;
            padding: 0.14rem 0.5rem;
            border-radius: 6px;
        }
        .nx-pill {
            display: inline-block;
            background: #F1F5F9;
            color: #334155;
            border: 1px solid #E2E8F0;
            padding: 0.16rem 0.55rem;
            border-radius: 999px;
            font-size: 0.73rem;
            font-weight: 600;
            margin-right: 0.32rem;
            margin-bottom: 0.32rem;
        }
        .nx-pill-accent {
            background: #EFF6FF;
            color: #1E40AF;
            border-color: #BFDBFE;
        }

        /* Chat & Form Containers */
        [data-testid="stChatMessage"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.55rem;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.03);
        }
        [data-testid="stForm"] {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 16px;
            padding: 1.25rem;
            box-shadow: 0 6px 18px rgba(15, 23, 42, 0.04);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _resolve_gemini_api_key(override_key: str = "") -> str:
    """Resolve Gemini API key from sidebar input, environment, or Streamlit secrets."""
    if override_key.strip():
        return override_key.strip()

    env_key = os.getenv("GEMINI_API_KEY", "").strip()
    if env_key:
        return env_key

    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "")
        if isinstance(secret_key, str) and secret_key.strip():
            return secret_key.strip()
    except Exception:
        pass

    return ""


def _parse_fee_amount(fees_text: str) -> int:
    """Extract numeric INR fee amount from a course fee string."""
    match = re.search(r"INR\s*([\d,]+)", fees_text)
    if not match:
        return 0
    return int(match.group(1).replace(",", ""))


def _navigate_to(section: str) -> None:
    """Switch active workspace section cleanly across reruns."""
    if section in NAV_SECTIONS:
        st.session_state["active_section"] = section


def _render_hero_banner(has_api_key: bool, leads_count: int, chat_count: int) -> None:
    """Render the Codenixia-branded executive header with live telemetry."""
    status_label = "AI ENGINE ONLINE" if has_api_key else "KB FALLBACK STANDBY"
    status_cls = "nx-status-pill nx-status-online" if has_api_key else "nx-status-pill"
    model_short = DEFAULT_MODEL.replace("gemini-", "Gemini ")
    st.markdown(
        f"""
        <div class="nx-hero">
            <div class="nx-hero-grid">
                <div>
                    <div class="nx-brand-row">
                        <span class="nx-brand-mark">CODENIXIA</span>
                        <span class="{status_cls}">● {status_label} &nbsp;|&nbsp; {model_short}</span>
                    </div>
                    <h1 class="nx-hero-title">AI Business Automation Assistant</h1>
                    <p class="nx-hero-sub">
                        Intelligent Course Counseling, Automated Lead Qualification, CRM Pipeline &amp; Real-Time Notification Suite
                    </p>
                    <div class="nx-tag-row">
                        <span class="nx-tag">7 Career Tracks</span>
                        <span class="nx-tag">NL Contact Extraction</span>
                        <span class="nx-tag">SQLite + CSV Sync</span>
                        <span class="nx-tag">Auto Lead Scoring</span>
                    </div>
                </div>
                <div class="nx-pulse-box">
                    <div class="nx-pulse-item">
                        <div class="nx-pulse-num">{leads_count}</div>
                        <div class="nx-pulse-lbl">Leads</div>
                    </div>
                    <div class="nx-pulse-item">
                        <div class="nx-pulse-num">{chat_count}</div>
                        <div class="nx-pulse-lbl">Chats</div>
                    </div>
                    <div class="nx-pulse-item">
                        <div class="nx-pulse-num">7</div>
                        <div class="nx-pulse-lbl">Tracks</div>
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_top_navigation() -> str:
    """Render a 4-section pill navigation bar supporting programmatic jumps."""
    if "active_section" not in st.session_state:
        st.session_state["active_section"] = "AI Chatbot"

    icons = {
        "AI Chatbot": "🤖 AI Chatbot",
        "Course Explorer": "🎓 Course Explorer",
        "Lead Form": "📝 Lead Form",
        "Admin Dashboard": "📊 Admin Dashboard",
    }
    cols = st.columns(len(NAV_SECTIONS))
    for idx, section in enumerate(NAV_SECTIONS):
        is_active = st.session_state["active_section"] == section
        if cols[idx].button(
            icons[section],
            key=f"nav_{section}",
            type="primary" if is_active else "secondary",
            width="stretch",
        ):
            _navigate_to(section)
            st.rerun()

    st.markdown("<hr style='margin:0.4rem 0 1.1rem 0; border-color:#E2E8F0;'>", unsafe_allow_html=True)
    return str(st.session_state["active_section"])


def _render_kpi_card(label: str, value: str | int, note: str, accent: str = "#1D4ED8") -> None:
    """Render a porcelain Slate KPI card."""
    st.markdown(
        f"""
        <div class="nx-kpi" style="--accent: {accent};">
            <div class="nx-kpi-lbl">{label}</div>
            <div class="nx-kpi-val">{value}</div>
            <div class="nx-kpi-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_automation_trace(lead_id: int, priority: str, mode: str) -> None:
    """Render a 4-step live execution trace confirming end-to-end automation."""
    st.markdown(
        f"""
        <div class="nx-pipeline">
            <div class="nx-pipeline-title">Automation Workflow Executed Successfully</div>
            <div class="nx-step-grid">
                <div class="nx-step">
                    <div class="nx-step-num">STEP 01 ✓</div>
                    <div class="nx-step-txt">Phone &amp; Email Validated</div>
                </div>
                <div class="nx-step">
                    <div class="nx-step-num">STEP 02 ✓</div>
                    <div class="nx-step-txt">Scored Priority: {priority}</div>
                </div>
                <div class="nx-step">
                    <div class="nx-step-num">STEP 03 ✓</div>
                    <div class="nx-step-txt">Saved to SQLite (#{lead_id})</div>
                </div>
                <div class="nx-step">
                    <div class="nx-step-num">STEP 04 ✓</div>
                    <div class="nx-step-txt">Dispatched ({mode})</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _process_chat_turn(prompt_text: str, api_key: str) -> None:
    """Execute one chatbot turn, extract inline contact details, log CSV, and update state."""
    st.session_state.messages.append({"role": "user", "content": prompt_text})

    extracted = extract_contact_details(prompt_text)
    if extracted["phone"]:
        st.session_state["prefill_phone"] = extracted["phone"]
    if extracted["email"]:
        st.session_state["prefill_email"] = extracted["email"]

    result = generate_assistant_reply(
        user_query=prompt_text,
        chat_history=st.session_state.messages[:-1],
        api_key=api_key,
        model_name=DEFAULT_MODEL,
    )
    intent = result["intent"]
    log_chat_message("user", prompt_text, intent=intent)
    log_chat_message("assistant", result["reply"], intent=intent)

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": result["reply"],
            "source": result["source"],
            "intent": intent,
            "matched_courses": result["matched_courses"],
            "extracted_contact": extracted,
            "error": result["error"],
        }
    )
    if result["matched_courses"]:
        st.session_state["last_matched_course"] = result["matched_courses"][0]


def _render_chatbot_tab(api_key: str) -> None:
    """Render the AI Assistant / Chatbot console with smart contact extraction & handoff."""
    col_head, col_clear = st.columns([4.5, 1])
    with col_head:
        st.subheader("AI Course & Admissions Console")
        st.caption(
            "Grounded in Codenixia's verified knowledge base first, enriched by Gemini AI with auto lead extraction."
        )
    with col_clear:
        if st.button("Reset Chat", width="stretch"):
            for key in ("messages", "last_matched_course", "prefill_phone", "prefill_email"):
                st.session_state.pop(key, None)
            st.rerun()

    if "messages" not in st.session_state:
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": (
                    "Welcome to **Codenixia AI Assistant**! Ask me about any of our 7 programs "
                    "(**Data Science, Data Analytics, AI/ML, Cloud, DevOps, Linux, Cybersecurity**) "
                    "or say **'I want to join AI/ML'** with your phone/email for instant form auto-fill."
                ),
                "source": "knowledge_base",
                "intent": "general",
                "matched_courses": [],
                "extracted_contact": {"phone": "", "email": ""},
                "error": None,
            }
        ]

    st.caption("Quick Starter Prompts")
    quick_prompts = [
        "Tell me about AI/ML fees and syllabus",
        "Compare Cloud and DevOps careers",
        "I want to join Data Science",
        "How do I submit a lead?",
    ]
    chip_cols = st.columns(len(quick_prompts))
    queued_prompt = st.session_state.pop("queued_chat_prompt", None)
    for idx, prompt_text in enumerate(quick_prompts):
        if chip_cols[idx].button(prompt_text, key=f"quick_prompt_{idx}", width="stretch"):
            queued_prompt = prompt_text

    user_input = st.chat_input("Ask about courses, fees, or share your phone/email to enroll...")
    active_prompt = queued_prompt or user_input
    if active_prompt:
        with st.spinner("Codenixia AI is preparing your response..."):
            _process_chat_turn(active_prompt, api_key)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg["role"] == "assistant" and msg.get("source"):
                source_label = "Gemini AI" if msg["source"] == "gemini" else "Knowledge Base"
                matched = msg.get("matched_courses") or []
                meta_text = f"Engine: **{source_label}**"
                if matched:
                    meta_text += f" | Track Match: **{', '.join(matched)}**"
                st.caption(meta_text)

                if msg.get("error"):
                    st.caption(f"Fallback note: {msg['error']}")

    last_msg = st.session_state.messages[-1] if st.session_state.messages else {}
    last_intent = last_msg.get("intent", "general")
    last_course = st.session_state.get("last_matched_course")
    has_extracted = bool(
        st.session_state.get("prefill_phone") or st.session_state.get("prefill_email")
    )

    if has_extracted:
        c_msg, c_btn = st.columns([3.2, 1])
        detected_parts = []
        if st.session_state.get("prefill_phone"):
            detected_parts.append(f"Phone: `{st.session_state['prefill_phone']}`")
        if st.session_state.get("prefill_email"):
            detected_parts.append(f"Email: `{st.session_state['prefill_email']}`")
        c_msg.success("Smart Extraction: " + " | ".join(detected_parts))
        if c_btn.button("Auto-Fill Lead Form →", type="primary", width="stretch"):
            if last_course:
                st.session_state["prefill_course"] = last_course
            _navigate_to("Lead Form")
            st.rerun()
    elif last_intent == "lead_keyword":
        c_msg, c_btn = st.columns([3.2, 1])
        c_msg.info(
            "Lead intent detected — proceed to the Lead Form to submit your details and trigger counselor follow-up."
        )
        if c_btn.button("Open Lead Form →", type="primary", width="stretch"):
            _navigate_to("Lead Form")
            st.rerun()
    elif last_intent == "enrollment_interest":
        c_msg, c_btn = st.columns([3.2, 1])
        c_msg.info(
            "Ready to enroll? Share your **Name, Phone, and Course** here, or jump directly to the Lead Form."
        )
        if c_btn.button("Enroll Now →", type="primary", width="stretch"):
            if last_course:
                st.session_state["prefill_course"] = last_course
            _navigate_to("Lead Form")
            st.rerun()
    elif last_course:
        if st.button(f"Apply for {last_course} in Lead Form →", type="secondary"):
            st.session_state["prefill_course"] = last_course
            _navigate_to("Lead Form")
            st.rerun()


def _render_course_explorer_tab() -> None:
    """Render harmonized Slate-Sapphire course cards, track comparison, and EMI calculator."""
    st.subheader("Course Matrix & Fee Intelligence")
    st.caption("Compare Codenixia tracks, inspect full syllabi, and calculate monthly EMIs.")

    f1, f2 = st.columns([2, 1])
    search_query = f1.text_input(
        "Search tracks, tools, or career roles",
        placeholder="e.g., Kubernetes, Power BI, SOC, PyTorch",
    )
    levels = sorted({course["level"] for course in COURSES.values()})
    selected_level = f2.selectbox("Filter by Level", options=["All Levels", *levels])

    filtered_courses = []
    for course in COURSES.values():
        if selected_level != "All Levels" and course["level"] != selected_level:
            continue
        haystack = " ".join(
            [course["name"], course["level"], *course["syllabus"], *course["career"]]
        ).lower()
        if search_query.strip() and search_query.strip().lower() not in haystack:
            continue
        filtered_courses.append(course)

    if not filtered_courses:
        st.warning("No courses matched your filter. Clear the search box to view all 7 tracks.")
    else:
        cols = st.columns(2)
        for idx, course in enumerate(filtered_courses):
            code, subtitle = COURSE_TRACKS.get(course["name"], ("CX-00", "Career Track"))
            with cols[idx % 2]:
                syllabus_html = "".join(f"<li>{item}</li>" for item in course["syllabus"][:3])
                career_pills = "".join(
                    f"<span class='nx-pill nx-pill-accent'>{role}</span>" for role in course["career"][:3]
                )
                st.markdown(
                    f"""
                    <div class="nx-course">
                        <div class="nx-course-head">
                            <div>
                                <div class="nx-course-title">{course['name']}</div>
                                <div style="font-size:0.78rem; color:#64748B;">{subtitle}</div>
                            </div>
                            <span class="nx-track-code">{code}</span>
                        </div>
                        <span class="nx-pill">{course['duration']}</span>
                        <span class="nx-pill">{course['fees']}</span>
                        <span class="nx-pill">{course['level']}</span>
                        <ul style="margin-top:0.45rem; margin-bottom:0.5rem; padding-left:1.15rem; color:#334155; font-size:0.87rem;">
                            {syllabus_html}
                        </ul>
                        <div>{career_pills}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                with st.expander(f"View full syllabus ({len(course['syllabus'])} modules)"):
                    for mod_idx, topic in enumerate(course["syllabus"], start=1):
                        st.write(f"{mod_idx}. {topic}")
                    st.caption(f"Target Roles: {', '.join(course['career'])}")

                b1, b2 = st.columns(2)
                if b1.button(f"Enroll in {course['name']} →", key=f"enroll_{course['name']}", width="stretch"):
                    st.session_state["prefill_course"] = course["name"]
                    _navigate_to("Lead Form")
                    st.rerun()
                if b2.button(f"Ask AI about {course['name']} →", key=f"ask_{course['name']}", width="stretch"):
                    st.session_state["queued_chat_prompt"] = (
                        f"Give me complete details, syllabus highlights, and career scope for {course['name']}."
                    )
                    _navigate_to("AI Chatbot")
                    st.rerun()

    st.divider()
    comp_col, emi_col = st.columns([1.45, 1])

    with comp_col:
        st.markdown("#### Side-by-Side Track Comparison")
        compare_selection = st.multiselect(
            "Select up to 3 courses to compare",
            options=get_course_names(),
            default=["AI/ML", "Data Science"],
            max_selections=3,
        )
        if compare_selection:
            rows = []
            for cname in compare_selection:
                c = COURSES[cname]
                rows.append(
                    {
                        "Course": c["name"],
                        "Duration": c["duration"],
                        "Fees": c["fees"],
                        "Level": c["level"],
                        "Modules": len(c["syllabus"]),
                        "Primary Career": c["career"][0],
                    }
                )
            st.dataframe(rows, width="stretch", hide_index=True)

    with emi_col:
        st.markdown("#### Smart Fee & EMI Calculator")
        emi_course = st.selectbox("Choose Course", options=get_course_names(), key="emi_course")
        tenure = st.select_slider("EMI Tenure (Months)", options=[3, 6, 9, 12], value=6)
        base_fee = _parse_fee_amount(COURSES[emi_course]["fees"])
        down_payment = int(base_fee * 0.2)
        monthly_emi = int((base_fee - down_payment) / tenure) if base_fee else 0
        st.metric("Total Program Fee", f"INR {base_fee:,}")
        st.write(f"- 20% Registration Deposit: **INR {down_payment:,}**")
        st.write(f"- Estimated Monthly EMI ({tenure} mo): **INR {monthly_emi:,}/mo**")


def _render_lead_form_tab() -> None:
    """Render the Lead Capture form with pre-fill values, validation, and 4-step pipeline trace."""
    st.subheader("Lead Capture & Automated Onboarding")
    st.caption(
        "Validated leads are scored automatically, saved in SQLite (`leads.db`), and dispatched via notification logs."
    )

    course_options = get_course_names()
    prefill_course = st.session_state.get("prefill_course")
    prefill_phone = st.session_state.get("prefill_phone", "")
    prefill_email = st.session_state.get("prefill_email", "")
    default_idx = course_options.index(prefill_course) if prefill_course in course_options else 0

    if prefill_course or prefill_phone or prefill_email:
        st.info("Smart Pre-fill Active: Fields populated from your Chatbot / Course Explorer selection.")

    with st.form("lead_capture_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Full Name *", placeholder="e.g., Rahul Sharma")
            phone = st.text_input(
                "Phone Number (10 digits) *",
                value=prefill_phone,
                placeholder="e.g., 9876543210",
            )
        with col2:
            email = st.text_input(
                "Email Address *",
                value=prefill_email,
                placeholder="e.g., rahul@example.com",
            )
            course = st.selectbox("Interested Course *", options=course_options, index=default_idx)

        message = st.text_area(
            "Message / Preferred Batch Timing (Optional)",
            placeholder="e.g., Looking for weekend batch, fee/EMI details, or placement support...",
        )
        submitted = st.form_submit_button("Submit Inquiry", type="primary", width="stretch")

    if submitted:
        is_valid, errors, cleaned_phone = validate_lead_input(name, phone, email, course)
        if not is_valid:
            for err in errors:
                st.error(err)
            return

        priority = score_lead_priority(course, message)
        lead_id = save_lead(
            name=name,
            phone=cleaned_phone,
            email=email,
            course=course,
            message=message,
            priority=priority,
            status="New",
        )
        notif = send_email_notification(
            name=name.strip(),
            phone=cleaned_phone,
            email=email.strip(),
            course=course,
            message=message,
            lead_id=lead_id,
            priority=priority,
        )
        for key in ("prefill_course", "prefill_phone", "prefill_email"):
            st.session_state.pop(key, None)

        st.session_state["last_submitted_lead"] = {
            "id": lead_id,
            "priority": priority,
            "mode": notif["mode"],
        }

        st.success("Thank you! Our team will contact you")
        _render_automation_trace(lead_id, priority, notif["mode"])

    last_lead = st.session_state.get("last_submitted_lead")
    if last_lead:
        if st.button("View Submitted Lead in Admin Dashboard →", type="secondary"):
            st.session_state.pop("last_submitted_lead", None)
            _navigate_to("Admin Dashboard")
            st.rerun()


def _style_slate_axes(fig: plt.Figure, ax: plt.Axes, title: str) -> None:
    """Style Matplotlib figures to match the unified Slate & Sapphire palette."""
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_title(title, fontsize=11, fontweight="bold", color="#0F172A", pad=12)
    ax.tick_params(colors="#334155", labelsize=9)
    ax.xaxis.label.set_color("#475569")
    ax.yaxis.label.set_color("#475569")
    for spine_name in ("top", "right"):
        ax.spines[spine_name].set_visible(False)
    for spine_name in ("left", "bottom"):
        ax.spines[spine_name].set_color("#CBD5E1")
    ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")


def _render_funnel_card(leads_df) -> None:
    """Render visual CRM Conversion Funnel progress bars."""
    total = max(len(leads_df), 1)
    status_counts = {
        status: int((leads_df["status"] == status).sum()) if not leads_df.empty and "status" in leads_df.columns else 0
        for status in LEAD_STATUSES
    }
    colors = {"New": "#2563EB", "Contacted": "#D97706", "Enrolled": "#059669"}

    rows_html = []
    for status in LEAD_STATUSES:
        count = status_counts[status]
        pct = int((count / total) * 100) if not leads_df.empty else 0
        rows_html.append(
            f"""
            <div class="nx-funnel-row">
                <div class="nx-funnel-meta">
                    <span>{status}</span>
                    <span>{count} ({pct}%)</span>
                </div>
                <div class="nx-funnel-track">
                    <div class="nx-funnel-fill" style="width:{pct}%; background:{colors[status]};"></div>
                </div>
            </div>
            """
        )

    st.markdown(
        f"""
        <div class="nx-card">
            <div style="font-family:'Plus Jakarta Sans',sans-serif; font-weight:700; font-size:1rem; margin-bottom:0.75rem; color:#0F172A;">
                CRM Conversion Funnel
            </div>
            {''.join(rows_html)}
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_admin_dashboard_tab() -> None:
    """Render the Admin Command Center with funnel metrics, charts, Lead Inspector, and system health."""
    st.subheader("Admin Command Center & CRM Analytics")

    leads_df = get_all_leads()
    course_counts_df = get_leads_by_course()
    intent_counts_df = get_chat_intent_counts()
    total_leads = get_leads_count()
    chat_count = get_chat_activity_count()
    high_priority_count = (
        int((leads_df["priority"] == "High").sum())
        if not leads_df.empty and "priority" in leads_df.columns
        else 0
    )
    enrolled_count = (
        int((leads_df["status"] == "Enrolled").sum())
        if not leads_df.empty and "status" in leads_df.columns
        else 0
    )
    top_course = str(course_counts_df.iloc[0]["course"]) if not course_counts_df.empty else "N/A"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        _render_kpi_card("Total Leads", total_leads, f"{enrolled_count} enrolled", "#1D4ED8")
    with k2:
        _render_kpi_card("High-Priority", high_priority_count, "Auto intent scored", "#D97706")
    with k3:
        _render_kpi_card("Chat Activity", chat_count, "Logged in CSV", "#059669")
    with k4:
        _render_kpi_card("Top Track", top_course, "Highest demand", "#4338CA")

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Leads per Course")
        if course_counts_df.empty:
            st.info("No leads captured yet. Submit a lead in the Lead Form to see analytics.")
        else:
            fig, ax = plt.subplots(figsize=(6, 3.8))
            bars = ax.bar(
                course_counts_df["course"],
                course_counts_df["lead_count"],
                color="#2563EB",
                edgecolor="#1E40AF",
                width=0.55,
            )
            _style_slate_axes(fig, ax, "Lead Distribution by Course")
            ax.set_ylabel("Leads")
            ax.tick_params(axis="x", rotation=25)
            ax.yaxis.get_major_locator().set_params(integer=True)
            for bar in bars:
                height = bar.get_height()
                ax.annotate(
                    f"{int(height)}",
                    xy=(bar.get_x() + bar.get_width() / 2, height),
                    xytext=(0, 4),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=9,
                    color="#0F172A",
                    fontweight="bold",
                )
            fig.tight_layout()
            st.pyplot(fig)
            plt.close(fig)

    with c2:
        st.markdown("#### Chat Intent Breakdown")
        if intent_counts_df.empty:
            st.info("No chat activity logged yet. Send a message in the AI Chatbot.")
        else:
            fig2, ax2 = plt.subplots(figsize=(6, 3.8))
            sapphire_scale = ["#1E3A8A", "#1D4ED8", "#3B82F6", "#60A5FA"]
            bars2 = ax2.barh(
                intent_counts_df["intent"],
                intent_counts_df["count"],
                color=sapphire_scale[: len(intent_counts_df)],
                height=0.52,
            )
            _style_slate_axes(fig2, ax2, "User Queries by Detected Intent")
            ax2.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1")
            ax2.grid(axis="y", visible=False)
            ax2.set_xlabel("Messages")
            ax2.xaxis.get_major_locator().set_params(integer=True)
            for bar in bars2:
                width = bar.get_width()
                ax2.annotate(
                    f"{int(width)}",
                    xy=(width, bar.get_y() + bar.get_height() / 2),
                    xytext=(5, 0),
                    textcoords="offset points",
                    ha="left",
                    va="center",
                    fontsize=9,
                    color="#0F172A",
                    fontweight="bold",
                )
            fig2.tight_layout()
            st.pyplot(fig2)
            plt.close(fig2)

    st.divider()
    st.markdown("#### Lead Pipeline & CRM Controls")

    if leads_df.empty:
        st.info("No leads stored in `leads.db` yet.")
    else:
        flt1, flt2, flt3 = st.columns([2, 1, 1])
        search_lead = flt1.text_input("Search leads (Name, Phone, or Email)", placeholder="Type to filter...")
        course_filter = flt2.selectbox("Course Filter", options=["All", *get_course_names()])
        status_filter = flt3.selectbox("Status Filter", options=["All", *LEAD_STATUSES])

        filtered_df = leads_df.copy()
        if course_filter != "All":
            filtered_df = filtered_df[filtered_df["course"] == course_filter]
        if status_filter != "All" and "status" in filtered_df.columns:
            filtered_df = filtered_df[filtered_df["status"] == status_filter]
        if search_lead.strip():
            q = search_lead.strip().lower()
            mask = (
                filtered_df["name"].str.lower().str.contains(q, na=False)
                | filtered_df["phone"].astype(str).str.contains(q, na=False)
                | filtered_df["email"].str.lower().str.contains(q, na=False)
            )
            filtered_df = filtered_df[mask]

        st.dataframe(filtered_df, width="stretch", hide_index=True)

        left_crm, right_crm = st.columns([1.25, 1])
        with left_crm:
            st.markdown("##### Lead Inspector & Status Update")
            lead_ids = leads_df["id"].tolist()
            selected_id = st.selectbox("Inspect Lead ID", options=lead_ids)
            lead_row = leads_df[leads_df["id"] == selected_id].iloc[0]
            st.markdown(
                f"""
                <div class="nx-card" style="margin-bottom:0.6rem;">
                    <div style="font-weight:700; font-size:1rem; color:#0F172A;">
                        #{int(lead_row['id'])} — {lead_row['name']}
                    </div>
                    <div style="font-size:0.84rem; color:#475569; margin:0.25rem 0;">
                        📞 {lead_row['phone']} &nbsp;|&nbsp; ✉️ {lead_row['email']}
                    </div>
                    <div style="margin:0.35rem 0;">
                        <span class="nx-pill nx-pill-accent">{lead_row['course']}</span>
                        <span class="nx-pill">Priority: {lead_row['priority']}</span>
                        <span class="nx-pill">Status: {lead_row['status']}</span>
                    </div>
                    <div style="font-size:0.84rem; color:#334155;">
                        <strong>Message:</strong> {lead_row['message'] or 'N/A'}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.form("crm_status_update"):
                u1, u2 = st.columns([1.4, 1])
                current_status_idx = (
                    LEAD_STATUSES.index(lead_row["status"])
                    if lead_row["status"] in LEAD_STATUSES
                    else 0
                )
                new_status = u1.selectbox("Set CRM Status", options=list(LEAD_STATUSES), index=current_status_idx)
                update_btn = u2.form_submit_button("Save Status", width="stretch")
            if update_btn:
                update_lead_status(int(selected_id), new_status)
                st.success(f"Lead #{selected_id} updated to '{new_status}'.")
                st.rerun()

        with right_crm:
            _render_funnel_card(leads_df)
            st.markdown("<br>", unsafe_allow_html=True)
            csv_bytes = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Download Filtered Leads (CSV)",
                data=csv_bytes,
                file_name="codenixia_leads.csv",
                mime="text/csv",
                width="stretch",
                type="primary",
            )

    st.divider()
    log_tab1, log_tab2, log_tab3 = st.tabs(
        [
            "Chat History (`chat_history.csv`)",
            "Email Automation Logs (`emails_log.txt`)",
            "System Health & Storage",
        ]
    )
    with log_tab1:
        chat_df = get_chat_history()
        if chat_df.empty:
            st.caption("No chat messages logged yet.")
        else:
            st.dataframe(chat_df.tail(30).iloc[::-1], width="stretch", hide_index=True)

    with log_tab2:
        email_logs = get_email_logs()
        if not email_logs.strip():
            st.caption("No email notifications logged yet.")
        else:
            st.code(email_logs[-4000:], language="text")

    with log_tab3:
        s1, s2, s3 = st.columns(3)
        s1.metric("SQLite Database", "Ready" if DEFAULT_DB_PATH.exists() else "Pending")
        s2.metric("Chat CSV Log", "Ready" if DEFAULT_CHAT_CSV.exists() else "Pending")
        s3.metric("Email Log File", "Active" if DEFAULT_EMAIL_LOG.exists() else "Standby")
        st.caption(f"Primary LLM Model: `{DEFAULT_MODEL}` | Course Catalog: `7 tracks`")


def main() -> None:
    """Configure page layout, Codenixia executive branding, sidebar, and programmatic navigation."""
    st.set_page_config(
        page_title="Codenixia - AI Business Assistant",
        page_icon="🤖",
        layout="wide",
    )
    init_db()
    _inject_custom_css()

    leads_total = get_leads_count()
    chats_total = get_chat_activity_count()

    with st.sidebar:
        st.markdown("## CODENIXIA")
        st.caption(COMPANY_INFO["tagline"])

        if st.button("Open Admin Dashboard", width="stretch"):
            _navigate_to("Admin Dashboard")
            st.rerun()

        st.divider()
        sidebar_key = st.text_input(
            "Gemini API Key (Optional Override)",
            type="password",
            help="Automatically loads GEMINI_API_KEY from .env or Streamlit Secrets if blank.",
        )
        resolved_key = _resolve_gemini_api_key(sidebar_key)
        if resolved_key:
            st.success("Gemini API: Connected")
        else:
            st.warning("Gemini API: Offline Fallback")

        st.divider()
        st.markdown("**Live Telemetry**")
        st.metric("Leads Captured", leads_total)
        st.metric("Chat Messages", chats_total)
        st.caption(f"Location: {COMPANY_INFO['location']} | {COMPANY_INFO['website']}")

    _render_hero_banner(bool(resolved_key), leads_total, chats_total)
    active_section = _render_top_navigation()

    if active_section == "AI Chatbot":
        _render_chatbot_tab(resolved_key)
    elif active_section == "Course Explorer":
        _render_course_explorer_tab()
    elif active_section == "Lead Form":
        _render_lead_form_tab()
    else:
        _render_admin_dashboard_tab()


if __name__ == "__main__":
    main()      slove problem ModuleNotFoundError: This app has encountered an error. The original error message is redacted to prevent data leaks. Full error details have been recorded in the logs (if you're on Streamlit Cloud, click on 'Manage app' in the lower right of your app).
Traceback:
File "/mount/src/codenixia-ai-assistant/app.py", line 8, in <module>
    import matplotlib.pyplot as plt
