"""
Google Calendar API Setup Helper

This script helps set up Google Calendar API authentication.
Run once to generate credentials.json, then run the main script.
"""

import os
import json
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.service_account import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth import default

SCOPES = ['https://www.googleapis.com/auth/calendar']
CREDENTIALS_FILE = 'credentials.json'
TOKEN_FILE = 'token.json'


def setup_credentials():
    """
    Set up Google Calendar API credentials.
    
    This function:
    1. Checks if credentials.json exists
    2. If not, guides user through OAuth2 setup
    3. Saves token.json for future runs
    """
    print("\n=== Google Calendar API Setup ===\n")
    
    if not os.path.exists(CREDENTIALS_FILE):
        print(f"ERROR: {CREDENTIALS_FILE} not found!")
        print("\nTo set up Google Calendar API:")
        print("1. Go to: https://console.cloud.google.com/")
        print("2. Create a new project")
        print("3. Enable the Google Calendar API")
        print("4. Go to 'Credentials' → 'Create Credentials' → 'OAuth 2.0 Client ID'")
        print("5. Choose 'Desktop application'")
        print("6. Download the JSON file and save it as 'credentials.json' in this folder")
        print("\nAfter saving credentials.json, run this script again.\n")
        return False
    
    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            CREDENTIALS_FILE, SCOPES)
        
        creds = None
        if os.path.exists(TOKEN_FILE):
            creds, _ = default(scopes=SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                creds = flow.run_local_server(port=0)
        
        # Save the credentials for next time
        with open(TOKEN_FILE, 'w') as token:
            token.write(creds.to_json())
        
        print("✓ Authentication successful!")
        print(f"✓ Token saved to {TOKEN_FILE}")
        print("\nYou can now run the main script.\n")
        return True
        
    except Exception as e:
        print(f"ERROR during authentication: {e}\n")
        return False


if __name__ == '__main__':
    setup_credentials()

