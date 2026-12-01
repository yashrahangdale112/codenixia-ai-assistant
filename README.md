# Codenixia - AI Business Automation Assistant

An enterprise-grade AI Business Assistant built with **Python**, **Streamlit**, **Google Gemini API (`google-genai`)**, and **SQLite** for the **Codenixia Round-1 Practical Assessment**.

---

## Key Features (All 6 Mandatory Modules + Advanced Extensions)

1. **AI Assistant / Chatbot (`llm_service.py`, `codenixia_data.py`, `automation.py`)**
   - Grounded in `codenixia_data.py` covering **Data Science, Data Analytics, AI/ML, Cloud, DevOps, Linux, and Cybersecurity** (duration, fees, syllabus, career paths).
   - Queries the local knowledge base first, then uses **Google Gemini (`gemini-3.8-flash`)** with model fallback and graceful local fallback if offline or API key is missing.
   - **Natural-Language Contact Extraction**: Automatically detects phone numbers and email addresses shared in chat and offers 1-click **"Auto-Fill Lead Form →"**.
   - Detects `"lead"` and enrollment intent (`"I want to join"`) with instant navigation handoffs.
2. **Interactive Course Matrix & EMI Calculator (`app.py`)**
   - Search and filter courses by level/skills, expand full module-by-module syllabi, compare up to 3 courses side-by-side, and estimate monthly EMIs.
3. **Lead Capture, Scoring & Pipeline Trace (`app.py`, `automation.py`)**
   - Validated fields: Full Name, Phone (10-digit validation), Email (format validation), Interested Course, and Message.
   - Automatically scores lead priority (`High`, `Warm`, `Standard`) and displays a **4-Step Live Automation Pipeline Trace** on submission.
4. **Data Storage & CRM (`database.py`)**
   - Persists leads in **SQLite** (`leads.db`, table `leads(id, name, phone, email, course, message, created_at, priority, status)`).
   - Logs all chatbot interactions with timestamps and detected intent to `chat_history.csv`.
5. **Automation Workflow (`automation.py`)**
   - On form submit: validates -> scores priority -> saves lead to SQLite -> triggers `send_email_notification()` logging email content to `emails_log.txt` (with optional SMTP support).
6. **Executive Admin Command Center (`app.py`)**
   - KPI cards, dual **Matplotlib** analytics (`Lead Distribution by Course` + `Chat Intent Breakdown`), **CRM Conversion Funnel**, **Lead Inspector** with inline status updates (`New`, `Contacted`, `Enrolled`), filtered **CSV Download**, and **System Health & Logs** tabs.
7. **Deployment & CI Ready**
   - Includes `requirements.txt`, `.streamlit/config.toml`, `.env.example`, `.gitignore`, `.gitattributes`, `DEPLOY.md`, and GitHub Actions CI (`.github/workflows/ci.yml`).

---

## Project Architecture

```mermaid
flowchart LR
    User["User / Prospective Student"] --> UI["Codenixia Streamlit UI (app.py)"]
    UI -->|Course Query| KB["Knowledge Base (codenixia_data.py)"]
    KB --> LLM["Gemini AI Service (llm_service.py)"]
    LLM -->|Grounded Reply| UI
    UI -->|NL Contact Extraction| Ext["extract_contact_details()"]
    Ext -->|Auto-Fill| Form["Lead Form"]
    UI -->|Chat Logs| CSV[("chat_history.csv")]
    Form -->|Validate + Score| Auto["automation.py"]
    Auto -->|Persist Lead| DB[("SQLite leads.db")]
    Auto -->|Trigger Notification| Email["send_email_notification() -> emails_log.txt"]
    DB --> Dash["Admin Command Center (Charts + Funnel + CRM Inspector + CSV)"]
    CSV --> Dash
    Email --> Dash
```

---

## Project Structure

```text
codenixia-ai-assistant/
├── .github/
│   └── workflows/
│       └── ci.yml        # GitHub Actions CI (pytest + Streamlit AppTest)
├── .streamlit/
│   └── config.toml       # Slate & Sapphire theme + headless server config
├── tests/
│   └── test_assistant.py # Automated unit & workflow tests
├── app.py                # Main Streamlit UI (4 interactive sections)
├── codenixia_data.py     # Codenixia courses & company knowledge base
├── database.py           # SQLite leads CRM & CSV chat history logging
├── automation.py         # Validation, NL extraction, scoring & email automation
├── llm_service.py        # Knowledge-base-first Gemini API integration + fallback
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
├── .gitignore            # Excludes .env, secrets, runtime DB/CSV/logs & caches
├── .gitattributes        # Consistent LF line endings across OSes
├── DEPLOY.md             # GitHub push & Streamlit Community Cloud guide
└── README.md             # Architecture, setup, and usage documentation
```

---

## Local Setup & Run Instructions

### 1. Clone & Install Dependencies
```bash
git clone <your-github-repo-url>
cd codenixia-ai-assistant
pip install -r requirements.txt
```

### 2. Configure Gemini API Key
1. Visit [Google AI Studio](https://aistudio.google.com/) and create a free API key.
2. Copy `.env.example` to `.env` and set your key:
   ```env
   GEMINI_API_KEY=your_actual_gemini_api_key_here
   ```

### 3. Run the App & Tests
```bash
streamlit run app.py
pytest -v
```

---

## Live Deployment (Streamlit Community Cloud)

See [DEPLOY.md](DEPLOY.md) for the complete 2-minute walkthrough:
1. Push this repo to a **Public** GitHub repository.
2. Deploy `app.py` on [share.streamlit.io](https://share.streamlit.io/).
3. Add `GEMINI_API_KEY = "your_actual_key"` under **Advanced settings -> Secrets**.
