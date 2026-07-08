import os
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import config

# Scopes needed for the agent
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/drive.readonly'
]

def get_google_credentials():
    """
    Constructs Google OAuth 2.0 Credentials using the long-lived refresh token
    stored in the environment variables.
    """
    creds = Credentials(
        token=None,  # We rely on refresh_token to get a new access token
        refresh_token=config.GOOGLE_REFRESH_TOKEN,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=config.GOOGLE_CLIENT_ID,
        client_secret=config.GOOGLE_CLIENT_SECRET,
        scopes=SCOPES
    )
    return creds

def get_gmail_service(creds):
    """Returns an authenticated Gmail API service client."""
    return build('gmail', 'v1', credentials=creds)

def get_drive_service(creds):
    """Returns an authenticated Google Drive API service client."""
    return build('drive', 'v3', credentials=creds)

if __name__ == "__main__":
    print("Testing Google API Client Initialization...")
    try:
        credentials = get_google_credentials()
        gmail_service = get_gmail_service(credentials)
        drive_service = get_drive_service(credentials)
        
        # Test a simple API call to verify authentication
        profile = gmail_service.users().getProfile(userId='me').execute()
        print(f"Successfully authenticated as: {profile.get('emailAddress')}")
        
        # Test Drive API
        results = drive_service.files().list(
            pageSize=10, fields="nextPageToken, files(id, name)").execute()
        items = results.get('files', [])
        print(f"Successfully connected to Drive. Found {len(items)} files in recent scope.")
        
    except Exception as e:
        print(f"Authentication failed: {e}")
