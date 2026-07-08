import os
import base64
from google_auth import get_google_credentials, get_gmail_service

def get_my_email_address(gmail_service):
    """Fetches the authenticated user's email address."""
    profile = gmail_service.users().getProfile(userId='me').execute()
    return profile.get('emailAddress')

def thread_has_draft(gmail_service, thread_id):
    """Checks if a given thread already contains a draft."""
    try:
        thread = gmail_service.users().threads().get(userId='me', id=thread_id).execute()
        messages = thread.get('messages', [])
        for msg in messages:
            # Check if any message in the thread has the 'DRAFT' label
            if 'DRAFT' in msg.get('labelIds', []):
                return True
    except Exception as e:
        print(f"Error checking thread for draft: {e}")
    return False

def get_header(headers, name):
    """Helper to extract a specific header value."""
    for header in headers:
        if header['name'].lower() == name.lower():
            return header['value']
    return ""

def get_email_body(payload):
    """Extracts plain text body from the email payload."""
    if 'parts' in payload:
        for part in payload['parts']:
            if part['mimeType'] == 'text/plain':
                data = part['body'].get('data', '')
                if data:
                    return base64.urlsafe_b64decode(data).decode('utf-8')
            elif 'parts' in part:
                return get_email_body(part)
    else:
        if payload['mimeType'] == 'text/plain':
            data = payload['body'].get('data', '')
            if data:
                return base64.urlsafe_b64decode(data).decode('utf-8')
    return ""

def fetch_candidate_emails(gmail_service, is_first_run=False):
    """
    Fetches emails from Inbox matching strict filtering criteria.
    """
    my_email = get_my_email_address(gmail_service)
    
    # Base query: Inbox, excluding promotions, updates, and already processed labels.
    query = "in:inbox -category:promotions -category:updates -label:Agent-Processed -label:Needs-Human"
    
    max_results = 25
    if is_first_run:
        query += " newer_than:2h"
        max_results = 15
        
    print(f"Fetching emails with query: {query}")
    
    try:
        response = gmail_service.users().messages().list(
            userId='me',
            q=query,
            maxResults=max_results
        ).execute()
        
        messages = response.get('messages', [])
        
        candidate_emails = []
        for msg_meta in messages:
            msg_id = msg_meta['id']
            thread_id = msg_meta['threadId']
            
            # Fetch full message details
            msg = gmail_service.users().messages().get(userId='me', id=msg_id, format='full').execute()
            
            headers = msg['payload']['headers']
            sender = get_header(headers, 'From')
            subject = get_header(headers, 'Subject')
            
            # 1. Filter out emails sent by the account owner
            if my_email in sender:
                print(f"Skipping (sent by owner): {subject}")
                continue
                
            # 2. Filter out emails belonging to a thread that already has a draft
            if thread_has_draft(gmail_service, thread_id):
                print(f"Skipping (draft exists in thread): {subject}")
                continue
                
            # Email passed all filters!
            body = get_email_body(msg['payload'])
            
            candidate_emails.append({
                'id': msg_id,
                'threadId': thread_id,
                'sender': sender,
                'subject': subject,
                'body': body
            })
            
        return candidate_emails
        
    except Exception as e:
        print(f"Error fetching emails: {e}")
        return []

if __name__ == "__main__":
    print("Testing Phase 3 Gmail Filtering...")
    try:
        credentials = get_google_credentials()
        gmail_service = get_gmail_service(credentials)
        
        candidates = fetch_candidate_emails(gmail_service, is_first_run=False)
        print(f"\nFound {len(candidates)} candidate emails:")
        for c in candidates:
            print(f"- {c['subject']} (From: {c['sender']})")
    except Exception as e:
        print(f"Error in testing: {e}")
