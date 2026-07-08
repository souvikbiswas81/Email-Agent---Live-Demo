import os
import json
import tempfile
import fitz  # PyMuPDF
import docx
from googleapiclient.http import MediaIoBaseDownload
import io
import config
from google_auth import get_google_credentials, get_drive_service

CACHE_FILE = "document_cache.json"

def get_drive_files_metadata(drive_service, folder_id):
    """
    Fetches the metadata (id, name, mimeType, modifiedTime) of all files in the given folder.
    Supports PDF and Word documents.
    """
    query = f"'{folder_id}' in parents and (mimeType='application/pdf' or mimeType='application/vnd.openxmlformats-officedocument.wordprocessingml.document') and trashed=false"
    
    results = drive_service.files().list(
        q=query,
        fields="nextPageToken, files(id, name, mimeType, modifiedTime)",
        pageSize=100
    ).execute()
    
    return results.get('files', [])

def download_drive_file(drive_service, file_id):
    """
    Downloads a file from Google Drive into a temporary file and returns its path.
    """
    request = drive_service.files().get_media(fileId=file_id)
    fh = io.BytesIO()
    downloader = MediaIoBaseDownload(fh, request)
    done = False
    while done is False:
        status, done = downloader.next_chunk()
        
    fh.seek(0)
    
    # Save to a temporary file
    temp_fd, temp_path = tempfile.mkstemp()
    with os.fdopen(temp_fd, 'wb') as f:
        f.write(fh.read())
        
    return temp_path

def extract_text_from_pdf(file_path):
    """Extracts text from a PDF file using PyMuPDF."""
    text = ""
    try:
        doc = fitz.open(file_path)
        for page in doc:
            text += page.get_text()
        doc.close()
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
    return text

def extract_text_from_docx(file_path):
    """Extracts text from a Word document using python-docx."""
    text = ""
    try:
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        print(f"Error extracting text from DOCX: {e}")
    return text

def load_cache():
    """Loads the local document cache."""
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_cache(cache):
    """Saves the local document cache."""
    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
        json.dump(cache, f, indent=4)

def get_knowledge_context(drive_service):
    """
    Main entry point for Phase 2.
    Checks Drive for documents, downloads and parses new/updated ones,
    updates the cache, and returns the combined text from all documents.
    """
    print("Fetching document metadata from Google Drive...")
    files = get_drive_files_metadata(drive_service, config.GOOGLE_DRIVE_FOLDER_ID)
    
    cache = load_cache()
    all_text = []
    cache_updated = False
    
    for f in files:
        file_id = f['id']
        file_name = f['name']
        modified_time = f['modifiedTime']
        mime_type = f['mimeType']
        
        # Check if file is in cache and up to date
        if file_id in cache and cache[file_id]['modifiedTime'] == modified_time:
            print(f"Using cached text for: {file_name}")
            all_text.append(f"--- Document: {file_name} ---\n{cache[file_id]['text']}")
            continue
            
        print(f"Downloading and parsing: {file_name}")
        temp_path = download_drive_file(drive_service, file_id)
        
        extracted_text = ""
        if mime_type == 'application/pdf':
            extracted_text = extract_text_from_pdf(temp_path)
        elif mime_type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
            extracted_text = extract_text_from_docx(temp_path)
            
        # Clean up temporary file
        os.remove(temp_path)
        
        # Update cache
        cache[file_id] = {
            'name': file_name,
            'modifiedTime': modified_time,
            'text': extracted_text
        }
        cache_updated = True
        
        all_text.append(f"--- Document: {file_name} ---\n{extracted_text}")
        
    if cache_updated:
        save_cache(cache)
        
    # Return concatenated text
    return "\n\n".join(all_text)

if __name__ == "__main__":
    print("Testing Phase 2 Knowledge Context Extraction...")
    try:
        credentials = get_google_credentials()
        drive_service = get_drive_service(credentials)
        context = get_knowledge_context(drive_service)
        print("\n--- Final Extracted Context Length ---")
        print(f"{len(context)} characters")
    except Exception as e:
        print(f"Error testing document handler: {e}")
