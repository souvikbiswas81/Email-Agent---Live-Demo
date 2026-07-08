import sys
from google_auth import get_google_credentials, get_gmail_service, get_drive_service
from document_handler import get_knowledge_context
from gmail_reader import fetch_candidate_emails
from llm_agent import triage_email, draft_response
from gmail_writer import create_draft_reply, apply_label_to_thread

def run_agent(is_first_run=False):
    print("--- Starting AI Email Agent ---")
    print(f"First run mode: {is_first_run}")
    
    # 1. Initialize API Clients
    print("Initializing Google APIs...")
    try:
        credentials = get_google_credentials()
        gmail_service = get_gmail_service(credentials)
        drive_service = get_drive_service(credentials)
    except Exception as e:
        print(f"CRITICAL: Failed to initialize Google APIs. {e}")
        sys.exit(1)
        
    # 2. Fetch Knowledge Context
    print("\n--- Fetching Knowledge Base ---")
    try:
        knowledge_context = get_knowledge_context(drive_service)
        print(f"Loaded knowledge context ({len(knowledge_context)} chars).")
    except Exception as e:
        print(f"CRITICAL: Failed to load knowledge context. {e}")
        sys.exit(1)
        
    # 3. Fetch Candidate Emails
    print("\n--- Fetching Candidate Emails ---")
    candidates = fetch_candidate_emails(gmail_service, is_first_run=is_first_run)
    print(f"Found {len(candidates)} emails to process.")
    
    # 4. Main Execution Loop
    for idx, email in enumerate(candidates):
        print(f"\n[{idx+1}/{len(candidates)}] Processing: '{email['subject']}' from {email['sender']}")
        
        thread_id = email['threadId']
        msg_id = email['id']
        
        # --- Stage 1: Triage ---
        print("Running Triage...")
        triage = triage_email(email['subject'], email['body'])
        
        if not triage.get('is_query', False):
            print("Verdict: Not a genuine query. Marking as processed.")
            apply_label_to_thread(gmail_service, thread_id, "Agent-Processed")
            continue
            
        # --- Stage 2: Drafting ---
        print("Verdict: Genuine query! Generating draft...")
        draft_result = draft_response(email['subject'], email['body'], knowledge_context)
        
        if not draft_result.get('answer_found', False):
            print("Verdict: Answer not found in knowledge docs. Flagging for human.")
            apply_label_to_thread(gmail_service, thread_id, "Needs-Human")
            continue
            
        # --- Finalizing (Idempotency Sequence) ---
        print("Verdict: Answer found! Creating draft...")
        draft = create_draft_reply(
            gmail_service=gmail_service,
            thread_id=thread_id,
            original_message_id=msg_id,
            to_email=email['sender'],
            original_subject=email['subject'],
            draft_body=draft_result.get('draft_body', '')
        )
        
        if draft:
            # IMMEDIATELY apply label to prevent duplicates on next run if crashed
            print("Draft created. Applying Agent-Processed label...")
            apply_label_to_thread(gmail_service, thread_id, "Agent-Processed")
        else:
            print("Failed to create draft.")

    print("\n--- Agent Run Complete ---")

if __name__ == "__main__":
    # If passed '--first-run' as an argument, it sets the flag
    is_first = '--first-run' in sys.argv
    run_agent(is_first_run=is_first)
