# GitHub Upload & Streamlit Cloud Deployment Guide

## 1. Create GitHub Repository & Push Code
1. Open https://github.com/new
2. Repository name: `codenixia-ai-assistant`
3. Visibility: **Public** (required for free Streamlit Community Cloud & evaluator access)
4. Leave **Add a README file**, **Add .gitignore**, and **Choose a license** unchecked (already configured in this folder).
5. Click **Create repository** and copy your repo URL (`https://github.com/<your-username>/codenixia-ai-assistant.git`).
6. Run in PowerShell:
   ```powershell
   cd "C:\Users\yash rahangdale\.gemini\antigravity\scratch\codenixia-ai-assistant"
   git remote add origin https://github.com/<your-username>/codenixia-ai-assistant.git
   git branch -M main
   git push -u origin main
   ```


> `.env`, `leads.db`, `chat_history.csv`, and `emails_log.txt` are excluded by `.gitignore`, so your API key and local test data are never pushed to GitHub.

---

## 2. Deploy Live on Streamlit Community Cloud
1. Go to https://share.streamlit.io/ and sign in with GitHub.
2. Click **Create app** -> **Deploy a public app from GitHub**.
3. Fill in:
   - **Repository**: `<your-username>/codenixia-ai-assistant`
   - **Branch**: `main`
   - **Main file path**: `app.py`
4. Click **Advanced settings...** -> **Secrets** and paste:
   ```toml
   GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
   ```
5. Click **Deploy!** and wait 1–2 minutes for the build to finish.
6. Copy your public live URL (e.g., `https://codenixia-ai-assistant.streamlit.app`) and verify all 4 sections:
   - **AI Chatbot**: Ask about AI/ML fees, test `"I want to join AI/ML, phone 9876543210, email test@example.com"`, and click **Auto-Fill Lead Form**.
   - **Course Explorer**: Filter courses, expand syllabus, test comparison table & EMI calculator.
   - **Lead Form**: Submit a lead and confirm the **4-Step Automation Workflow Trace**.
   - **Admin Dashboard**: Verify KPI cards, both Matplotlib charts, CRM Funnel, Lead Inspector, CSV download, and Logs.
