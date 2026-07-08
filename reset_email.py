import os
from google_auth import get_google_credentials, get_gmail_service

def reset_emails():
    print("Resetting emails...")
    credentials = get_google_credentials()
    gmail_service = get_gmail_service(credentials)
    
    try:
        # First, find the ID of the 'Needs-Human' label
        results = gmail_service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        needs_human_id = None
        for label in labels:
            if label['name'].lower() == 'needs-human':
                needs_human_id = label['id']
                break
                
        if needs_human_id:
            # Search for threads with this label
            query = f"label:Needs-Human"
            response = gmail_service.users().threads().list(userId='me', q=query).execute()
            threads = response.get('threads', [])
            
            for thread in threads:
                gmail_service.users().threads().modify(
                    userId='me',
                    id=thread['id'],
                    body={'removeLabelIds': [needs_human_id]}
                ).execute()
                print(f"Successfully removed 'Needs-Human' label from thread {thread['id']}.")
        else:
            print("Needs-Human label not found, skipping reset.")
    except Exception as e:
        print(f"Failed to reset emails: {e}")

if __name__ == "__main__":
    reset_emails()
