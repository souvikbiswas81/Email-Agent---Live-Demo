# Tasks for Gmail Customer Query Draft Agent

This document breaks down the PRD into atomic tasks, phased by dependency.

## Phase 1: Project Setup and Authentication
*Dependencies: None*

- [ ] Set up the project repository, basic structure, and package manager (e.g., Python `requirements.txt` or Node `package.json`).
- [ ] Implement secure loading of environment variables (`GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN`, `GROQ_API_KEY`).
- [ ] Implement OAuth 2.0 authentication flow for Google Workspace (Gmail and Drive scopes).
- [ ] Create a utility script to facilitate generating the initial long-lived refresh token via Google OAuth 2.0 Playground.
- [ ] Implement Google API client initialization using the stored refresh token.

## Phase 2: Knowledge Document Handling (Google Drive)
*Dependencies: Phase 1*

- [ ] Implement a function to list and fetch metadata (like `modifiedTime`) for PDF and Word documents in a specific Google Drive folder.
- [ ] Implement a function to download document files from Google Drive.
- [ ] Implement text extraction functionality for `.pdf` files.
- [ ] Implement text extraction functionality for `.docx` files.
- [ ] Implement a local caching mechanism to store extracted text and avoid re-downloading/re-parsing unless a document's `modifiedTime` changes.

## Phase 3: Gmail Interaction - Reading and Filtering
*Dependencies: Phase 1*

- [ ] Implement a function to fetch emails from the user's Inbox.
- [ ] Add filter logic to exclude emails in `CATEGORY_PROMOTIONS` and `CATEGORY_UPDATES`.
- [ ] Add filter logic to exclude emails sent by the account owner.
- [ ] Add filter logic to exclude emails carrying the `Agent-Processed` or `Needs-Human` labels.
- [ ] Add filter logic to exclude emails belonging to threads that already have a draft.
- [ ] Implement "First Run" logic: limit the fetch to a maximum of 10-15 emails received within the last 2 hours.
- [ ] Implement "Steady State" logic: limit the fetch to a maximum of 25 emails per run to avoid rate limits.

## Phase 4: LLM Integration (Triage and Drafting)
*Dependencies: Phase 2 (for knowledge context)*

- [ ] Initialize the Groq API client.
- [ ] Implement retry logic with exponential backoff for handling Groq API rate limits (HTTP 429).
- [ ] **Stage 1 (Triage):** Implement prompt and API call using `llama-3.1-8b-instant` to determine if an email is a genuine query (`is_query: true/false`).
- [ ] **Stage 2 (Drafting):** Implement prompt and API call using `llama-3.3-70b-versatile`, injecting email body and cached knowledge document text.
- [ ] Enforce structured JSON output for Stage 2 to strictly return `answer_found` (boolean) and `draft_body` (string).

## Phase 5: Gmail Interaction - Writing and Labeling
*Dependencies: Phase 3*

- [ ] Implement a function to create a draft reply within an existing email thread.
- [ ] Ensure there is **no code path** that sends an email (drafts only).
- [ ] Implement a function to apply specific labels (`Agent-Processed`, `Needs-Human`) to an email thread.

## Phase 6: Core Orchestration and Workflow
*Dependencies: Phase 3, Phase 4, Phase 5*

- [ ] Create the main execution loop to iterate over filtered candidate emails.
- [ ] Integrate Stage 1 Triage: If `is_query` is false, apply `Agent-Processed` label and skip to next email.
- [ ] Integrate Stage 2 Drafting: If `answer_found` is false, apply `Needs-Human` label, do not draft, and skip.
- [ ] If `answer_found` is true, orchestrate the strict idempotency sequence:
    1. Create the Gmail draft.
    2. Immediately apply the `Agent-Processed` label.

## Phase 7: Deployment and Scheduling
*Dependencies: Phase 6*

- [ ] Create a GitHub Actions workflow file (`.github/workflows/agent.yml`).
- [ ] Configure the workflow with a `cron` trigger to run hourly.
- [ ] Set up the GitHub Actions environment to inject GitHub Secrets into the runner's environment variables.
- [ ] Ensure the workflow correctly installs dependencies and executes the main agent script.
