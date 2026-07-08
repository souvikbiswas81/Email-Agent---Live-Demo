import os
import sys
from docx import Document
from googleapiclient.http import MediaFileUpload
from google_auth import get_google_credentials, get_drive_service, get_gmail_service
from config import GOOGLE_DRIVE_FOLDER_ID

def setup_test():
    print("Setting up the perfect test environment...")
    
    # 1. Create a Word Document
    doc_path = "refund_policy.docx"
    print(f"Creating {doc_path}...")
    doc = Document()
    doc.add_heading('AcmeCorp Refund Policy', 0)
    doc.add_paragraph(
        "At AcmeCorp, we want our customers to be completely satisfied. "
        "We offer a full 30-day money-back guarantee on all software purchases. "
        "To request a refund, please send an email to billing@acmecorp.com with your original order number. "
        "Refunds take 3-5 business days to process and appear on your credit card statement. "
        "Unfortunately, we cannot offer refunds for subscriptions that have been active for more than 30 days."
    )
    doc.save(doc_path)
    
    # 2. Initialize APIs
    credentials = get_google_credentials()
    drive_service = get_drive_service(credentials)
    gmail_service = get_gmail_service(credentials)
    
    # 3. Upload to Google Drive
    print(f"Uploading {doc_path} to Google Drive folder: {GOOGLE_DRIVE_FOLDER_ID}...")
    file_metadata = {
        'name': 'Refund Policy.docx',
        'parents': [GOOGLE_DRIVE_FOLDER_ID]
    }
    media = MediaFileUpload(doc_path, mimetype='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
    uploaded_file = drive_service.files().create(
        body=file_metadata,
        media_body=media,
        fields='id'
    ).execute()
    print(f"Uploaded successfully! File ID: {uploaded_file.get('id')}")
    
    # 4. Clear the local cache so the agent is forced to download the new file
    if os.path.exists("document_cache.json"):
        os.remove("document_cache.json")
        print("Cleared local document cache.")
        
    # 5. Remove the 'Needs-Human' label from your email so the agent processes it again
    print("Finding emails with 'Needs-Human' label to reset them...")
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
                print(f"Reset thread {thread['id']} (removed Needs-Human label).")
        else:
            print("Needs-Human label not found, skipping reset.")
    except Exception as e:
        print(f"Failed to reset emails: {e}")
        
    print("Setup complete! We are ready to run the agent.")

if __name__ == "__main__":
    setup_test()
