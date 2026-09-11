# 🤖 AI Email Agent

An AI-powered Gmail automation agent that automatically identifies genuine customer queries, retrieves relevant information from a knowledge base, and generates grounded email draft responses for human review.

The agent is designed with a human-in-the-loop approach — it **never sends emails automatically**.

---

## 🚀 Overview

The AI Email Agent monitors a Gmail inbox and processes incoming emails through a two-stage AI pipeline:

1. **Email Triage** – Determines whether an email is a genuine customer query.
2. **AI Draft Generation** – Generates a response only when the required information is available in the configured knowledge documents.

If the required information cannot be found, the email is flagged as **Needs-Human** instead of generating a potentially inaccurate response.

---

## ✨ Key Features

- 📩 Automated Gmail inbox monitoring
- 🤖 AI-based customer query detection
- 🧠 Two-stage LLM architecture
- 📚 Knowledge-grounded response generation
- ✍️ Automatic Gmail draft creation
- 👤 Human-in-the-loop review
- 🛡️ No autonomous email sending
- 🚫 Hallucination prevention through answer validation
- 🔄 Idempotent email processing
- 🏷️ Gmail label-based state management
- 📄 PDF and DOCX knowledge-base support
- ☁️ Google Drive integration
- ⚙️ GitHub Actions scheduled execution
- 🔐 OAuth 2.0 authentication
- 🚦 Retry and rate-limit handling

---

## 🏗️ Architecture

```text
GitHub Actions
      │
      ▼
Authenticate with Gmail + Google Drive
      │
      ▼
Load Knowledge Documents
      │
      ▼
Fetch Candidate Emails
      │
      ▼
┌─────────────────────────┐
│   Stage 1: AI Triage    │
│                         │
│ Customer Query?         │
└────────────┬────────────┘
             │
       ┌─────┴─────┐
       │           │
      NO          YES
       │           │
       ▼           ▼
Agent-Processed   Stage 2
                  AI Drafting
                       │
                ┌──────┴──────┐
                │             │
          Answer Found    No Answer
                │             │
                ▼             ▼
          Gmail Draft     Needs-Human
