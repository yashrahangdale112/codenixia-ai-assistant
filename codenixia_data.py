"""Knowledge base for Codenixia courses and business information."""

from __future__ import annotations

import re
from typing import Any

COMPANY_INFO: dict[str, Any] = {
    "name": "Codenixia",
    "location": "Pune, India",
    "website": "https://www.codenixia.com",
    "email": "admissions@codenixia.com",
    "tagline": "Industry-Ready Tech Training & AI/LLM Internship Programs",
    "training_modes": ["Live Online", "Classroom (Pune)", "Hybrid"],
    "highlights": [
        "Hands-on real-world capstone projects",
        "1-on-1 mentorship and doubt resolution",
        "Resume building, mock interviews, and placement assistance",
        "Internship and industry certification support",
    ],
}

COURSES: dict[str, dict[str, Any]] = {
    "Data Science": {
        "name": "Data Science",
        "aliases": ["data science", "ds", "data scientist"],
        "duration": "6 Months",
        "fees": "INR 45,000 (EMI options available)",
        "level": "Beginner to Advanced",
        "syllabus": [
            "Python Programming, NumPy & Pandas",
            "Statistics, Probability & Exploratory Data Analysis (EDA)",
            "Data Visualization (Matplotlib, Seaborn, Plotly)",
            "Supervised & Unsupervised Machine Learning",
            "SQL & Database Management",
            "Deep Learning Basics & End-to-End Capstone Project",
        ],
        "career": [
            "Data Scientist",
            "ML Data Analyst",
            "Applied AI Associate",
            "Business Intelligence Specialist",
        ],
    },
    "Data Analytics": {
        "name": "Data Analytics",
        "aliases": ["data analytics", "data analyst", "analytics", "power bi", "tableau"],
        "duration": "4 Months",
        "fees": "INR 30,000 (EMI options available)",
        "level": "Beginner Friendly",
        "syllabus": [
            "Advanced Excel & Business Reporting",
            "SQL Queries, Joins & Window Functions",
            "Python for Data Analysis (Pandas & NumPy)",
            "Power BI & Tableau Interactive Dashboards",
            "KPI Design, A/B Testing & Business Storytelling",
        ],
        "career": [
            "Data Analyst",
            "Business Analyst",
            "BI Developer",
            "Operations Analyst",
        ],
    },
    "AI/ML": {
        "name": "AI/ML",
        "aliases": [
            "ai/ml",
            "ai ml",
            "aiml",
            "artificial intelligence",
            "machine learning",
            "generative ai",
            "gen ai",
            "llm",
        ],
        "duration": "6 Months",
        "fees": "INR 50,000 (EMI options available)",
        "level": "Intermediate to Advanced",
        "syllabus": [
            "Python, Linear Algebra & Optimization Foundations",
            "Machine Learning Algorithms (Regression, Trees, Ensembles)",
            "Deep Learning with PyTorch / TensorFlow (CNNs, RNNs)",
            "NLP, Transformers & Large Language Models (LLMs)",
            "RAG Pipelines, Prompt Engineering & AI Agents",
            "Model Deployment with FastAPI & Streamlit",
        ],
        "career": [
            "AI/ML Engineer",
            "Generative AI Developer",
            "LLM Application Engineer",
            "NLP Engineer",
        ],
    },
    "Cloud": {
        "name": "Cloud",
        "aliases": ["cloud", "cloud computing", "aws", "azure", "gcp"],
        "duration": "3.5 Months",
        "fees": "INR 32,000 (EMI options available)",
        "level": "Beginner to Intermediate",
        "syllabus": [
            "Cloud Architecture & Virtualization Fundamentals",
            "AWS Core Services (EC2, S3, IAM, VPC, RDS, Lambda)",
            "Microsoft Azure & GCP Overview",
            "Cloud Networking, Load Balancing & Auto Scaling",
            "Cloud Security, Cost Optimization & Monitoring",
        ],
        "career": [
            "Cloud Engineer",
            "AWS Solutions Architect Associate",
            "Cloud Support Engineer",
            "Infrastructure Associate",
        ],
    },
    "DevOps": {
        "name": "DevOps",
        "aliases": ["devops", "dev ops", "ci/cd", "cicd", "docker", "kubernetes"],
        "duration": "4 Months",
        "fees": "INR 38,000 (EMI options available)",
        "level": "Intermediate",
        "syllabus": [
            "Git, GitHub Workflows & Branching Strategies",
            "CI/CD Pipelines with GitHub Actions & Jenkins",
            "Containerization with Docker & Docker Compose",
            "Container Orchestration with Kubernetes",
            "Infrastructure as Code (Terraform & Ansible)",
            "Monitoring & Logging (Prometheus & Grafana)",
        ],
        "career": [
            "DevOps Engineer",
            "Site Reliability Engineer (SRE)",
            "Build & Release Engineer",
            "Platform Engineer",
        ],
    },
    "Linux": {
        "name": "Linux",
        "aliases": ["linux", "ubuntu", "red hat", "rhel", "shell scripting", "bash"],
        "duration": "2 Months",
        "fees": "INR 15,000",
        "level": "Beginner to Intermediate",
        "syllabus": [
            "Linux Architecture, Filesystem & CLI Mastery",
            "User, Group & Permission Management",
            "Process Management, Systemd & Networking Tools",
            "Package Management & Storage Administration",
            "Bash / Shell Scripting & Cron Automation",
        ],
        "career": [
            "Linux System Administrator",
            "Systems Engineer",
            "Technical Support Engineer",
            "Junior DevOps / Cloud Admin",
        ],
    },
    "Cybersecurity": {
        "name": "Cybersecurity",
        "aliases": ["cybersecurity", "cyber security", "ethical hacking", "soc", "infosec"],
        "duration": "5 Months",
        "fees": "INR 42,000 (EMI options available)",
        "level": "Beginner to Advanced",
        "syllabus": [
            "Networking Fundamentals, TCP/IP & Firewalls",
            "Information Security Principles & Threat Modeling",
            "Vulnerability Assessment & Penetration Testing (VAPT)",
            "Web Application Security (OWASP Top 10)",
            "SIEM, SOC Operations & Incident Response",
        ],
        "career": [
            "Cybersecurity Analyst",
            "SOC Analyst",
            "Penetration Tester",
            "Information Security Associate",
        ],
    },
}


def get_course_names() -> list[str]:
    """Return the ordered list of Codenixia course names."""
    return list(COURSES.keys())


def find_matching_courses(query: str) -> list[dict[str, Any]]:
    """Find courses whose name or aliases match the user query."""
    if not query or not query.strip():
        return []

    normalized = query.lower()
    matches: list[dict[str, Any]] = []

    for course in COURSES.values():
        terms = [course["name"].lower(), *course["aliases"]]
        for term in terms:
            pattern = rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])"
            if re.search(pattern, normalized):
                matches.append(course)
                break

    return matches


def format_course_details(course: dict[str, Any]) -> str:
    """Format a single course dictionary into readable Markdown."""
    syllabus_lines = "\n".join(f"- {topic}" for topic in course["syllabus"])
    career_roles = ", ".join(course["career"])
    return (
        f"### {course['name']}\n"
        f"- **Duration:** {course['duration']}\n"
        f"- **Fees:** {course['fees']}\n"
        f"- **Level:** {course['level']}\n"
        f"- **Key Syllabus:**\n{syllabus_lines}\n"
        f"- **Career Paths:** {career_roles}"
    )



def build_knowledge_context(query: str | None = None) -> str:
    """Build Codenixia knowledge base text for LLM grounding."""
    matched = find_matching_courses(query or "")
    target_courses = matched if matched else list(COURSES.values())

    sections = [
        f"Organization: {COMPANY_INFO['name']} ({COMPANY_INFO['location']})",
        f"Website: {COMPANY_INFO['website']} | Admissions Email: {COMPANY_INFO['email']}",
        f"Training Modes: {', '.join(COMPANY_INFO['training_modes'])}",
        "Program Highlights: " + "; ".join(COMPANY_INFO["highlights"]),
        "",
        "Courses:",
    ]
    for course in target_courses:
        sections.append(format_course_details(course))
        sections.append("")

    return "\n".join(sections).strip()
