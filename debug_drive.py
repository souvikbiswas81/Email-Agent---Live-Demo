import os
from google_auth import get_google_credentials, get_drive_service
from config import GOOGLE_DRIVE_FOLDER_ID

def debug_folder_access():
    print(f"Checking access to Google Drive Folder: {GOOGLE_DRIVE_FOLDER_ID}")
    
    credentials = get_google_credentials()
    drive_service = get_drive_service(credentials)
    
    try:
        folder = drive_service.files().get(
            fileId=GOOGLE_DRIVE_FOLDER_ID, 
            fields="id, name, mimeType, owners",
            supportsAllDrives=True
        ).execute()
        print("SUCCESS! The API can see the folder.")
        print(f"Folder Name: {folder.get('name')}")
    except Exception as e:
        print("CRITICAL ERROR: The API cannot see the folder itself!")
        print(f"Error details: {e}")
        return

    try:
        print("\nChecking files inside the folder...")
        query = f"'{GOOGLE_DRIVE_FOLDER_ID}' in parents and trashed=false"
        results = drive_service.files().list(
            q=query,
            pageSize=100,
            fields="files(id, name, mimeType)",
            includeItemsFromAllDrives=True,
            supportsAllDrives=True
        ).execute()
        files = results.get('files', [])
        if not files:
            print("The folder is empty.")
        else:
            for f in files:
                print(f" - {f['name']} ({f['mimeType']})")
    except Exception as e:
        print(f"Error listing files: {e}")

if __name__ == "__main__":
    debug_folder_access()
