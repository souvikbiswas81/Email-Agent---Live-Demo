import base64
from email.message import EmailMessage

def create_draft_reply(gmail_service, thread_id, original_message_id, to_email, original_subject, draft_body):
    """
    Creates a draft reply attached to an existing thread.
    Crucially, this uses the drafts().create() endpoint and never sends the email.
    """
    try:
        message = EmailMessage()
        message.set_content(draft_body)

        message['To'] = to_email
        
        # Format subject properly for a reply
        if not original_subject.lower().startswith('re:'):
            subject = f"Re: {original_subject}"
        else:
            subject = original_subject
            
        message['Subject'] = subject
        
        # These headers ensure the draft stays in the same thread
        message['In-Reply-To'] = original_message_id
        message['References'] = original_message_id

        # Encode the message to base64url format
        encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()

        create_message = {
            'message': {
                'raw': encoded_message,
                'threadId': thread_id
            }
        }

        # Safe operation: create draft only, no sending.
        draft = gmail_service.users().drafts().create(
            userId='me',
            body=create_message
        ).execute()
        
        print(f"Draft created successfully. Draft ID: {draft['id']}")
        return draft
        
    except Exception as e:
        print(f"Error creating draft: {e}")
        return None

def get_or_create_label(gmail_service, label_name):
    """
    Searches for a label by name. If it doesn't exist, it creates it.
    Returns the internal labelId.
    """
    try:
        results = gmail_service.users().labels().list(userId='me').execute()
        labels = results.get('labels', [])
        
        for label in labels:
            if label['name'].lower() == label_name.lower():
                return label['id']
                
        # Label doesn't exist, create it
        new_label = {
            'name': label_name,
            'labelListVisibility': 'labelShow',
            'messageListVisibility': 'show'
        }
        
        created_label = gmail_service.users().labels().create(
            userId='me',
            body=new_label
        ).execute()
        
        print(f"Created new label: {label_name}")
        return created_label['id']
        
    except Exception as e:
        print(f"Error getting/creating label: {e}")
        return None

def apply_label_to_thread(gmail_service, thread_id, label_name):
    """
    Applies a specified label to an entire thread.
    """
    label_id = get_or_create_label(gmail_service, label_name)
    if not label_id:
        print("Could not retrieve label ID, skipping label application.")
        return False
        
    try:
        body = {
            'addLabelIds': [label_id]
        }
        
        gmail_service.users().threads().modify(
            userId='me',
            id=thread_id,
            body=body
        ).execute()
        
        print(f"Successfully applied label '{label_name}' to thread {thread_id}")
        return True
        
    except Exception as e:
        print(f"Error applying label to thread: {e}")
        return False

if __name__ == "__main__":
    print("Testing Phase 5 Gmail Writer (Dry Run Mode)...")
    # Doing a dry run of the MIME generation to ensure safety and logic
    
    test_body = "This is a test draft body from the AI agent."
    test_msg = EmailMessage()
    test_msg.set_content(test_body)
    test_msg['To'] = "customer@example.com"
    test_msg['Subject'] = "Re: Help me"
    test_msg['In-Reply-To'] = "12345"
    test_msg['References'] = "12345"
    
    encoded = base64.urlsafe_b64encode(test_msg.as_bytes()).decode()
    print("\nGenerated MIME String (Base64Url):")
    print(encoded[:100] + "...")
    print("\nDry run successful. No API calls made in testing block.")
