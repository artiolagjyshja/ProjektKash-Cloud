import os
import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/drive.file']

def get_drive_service():
    """Shows basic usage of the Drive v3 API."""
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                raise FileNotFoundError("Skedari 'credentials.json' nuk u gjet! Ju lutem vendoseni në dosjen e projektit.")
                
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    service = build('drive', 'v3', credentials=creds)
    return service

def upload_to_drive(filepath, filename):
    """Uploads a file to Google Drive and returns the file ID and Web View Link."""
    service = get_drive_service()
    
    file_metadata = {'name': filename}
    media = MediaFileUpload(filepath, resumable=True)
    
    file = service.files().create(body=file_metadata,
                                    media_body=media,
                                    fields='id, webViewLink').execute()
    
    # Optional: Make file readable by anyone with the link (so webViewLink works easier)
    # Be careful with privacy here. For a department app, maybe you want restricted access.
    # For this demo, let's keep it private or add permissions if needed.
    
    print(f'File ID: {file.get("id")}')
    return file.get('id'), file.get('webViewLink')

def delete_from_drive(file_id):
    """Deletes a file from Google Drive."""
    try:
        service = get_drive_service()
        service.files().delete(fileId=file_id).execute()
        print(f"File with ID {file_id} deleted.")
    except Exception as e:
        print(f"An error occurred: {e}")
