"""
Gmail client for fetching emails via Google API.
Handles OAuth2 authentication and email retrieval.
Read-only scope - never deletes or modifies emails.
"""

import os
import pickle
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from google.api_core import retry
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from src.config import get_settings

# Gmail API scope (read-only)
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# Credentials storage path
CREDENTIALS_DIR = Path("credentials")
TOKEN_FILE = CREDENTIALS_DIR / "token.pickle"
CREDENTIALS_FILE = CREDENTIALS_DIR / "credentials.json"


class GmailClient:
    """
    Gmail API client for fetching and processing emails.
    Handles authentication, token refresh, and email retrieval.
    """

    def __init__(self):
        """Initialize Gmail client with authentication."""
        self.service = None
        self._authenticate()

    def _authenticate(self) -> None:
        """
        Authenticate with Gmail API.
        Uses stored token if available, otherwise opens OAuth flow.
        """
        self.service = build('gmail', 'v1', credentials=self._get_credentials())

    def _get_credentials(self) -> Credentials:
        """
        Get valid credentials for Gmail API.
        Reuses stored token if valid, otherwise runs OAuth flow.
        """
        creds = None

        # Load existing token if available
        if TOKEN_FILE.exists():
            with open(TOKEN_FILE, 'rb') as token:
                creds = pickle.load(token)

        # If credentials are expired or invalid, refresh or re-authenticate
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        elif not creds or not creds.valid:
            # Run OAuth flow if no valid credentials
            if not CREDENTIALS_FILE.exists():
                raise FileNotFoundError(
                    f"credentials.json not found at {CREDENTIALS_FILE}\n"
                    f"Please download it from Google Cloud Console (see GMAIL_SETUP_GUIDE.md)"
                )
            
            flow = InstalledAppFlow.from_client_secrets_file(
                CREDENTIALS_FILE,
                SCOPES
            )
            creds = flow.run_local_server(port=8081)

        # Save credentials for next time
        CREDENTIALS_DIR.mkdir(exist_ok=True)
        with open(TOKEN_FILE, 'wb') as token:
            pickle.dump(creds, token)

        return creds

    @retry.Retry()
    def fetch_unread_emails(self, max_results: int = 10) -> List[Dict]:
        """
        Fetch unread emails from Gmail.
        
        Args:
            max_results: Maximum number of emails to fetch (default 10)
        
        Returns:
            List of email dictionaries with metadata and body
        """
        try:
            # Get list of unread messages
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',  # Only unread emails
                maxResults=max_results
            ).execute()

            messages = results.get('messages', [])
            emails = []

            for message in messages:
                email_data = self._parse_message(message['id'])
                if email_data:
                    emails.append(email_data)

            return emails

        except HttpError as error:
            print(f"An error occurred: {error}")
            return []

    def get_thread_history(self, thread_id: str, max_results: int = 5) -> List[Dict]:
        """
        Fetch email thread history (previous emails from same company).
        Used for RAG context.
        
        Args:
            thread_id: Gmail thread ID
            max_results: Maximum number of messages to fetch (default 5)
        
        Returns:
            List of email dictionaries from the thread
        """
        try:
            # Get full thread
            thread = self.service.users().threads().get(
                userId='me',
                id=thread_id,
                format='full'
            ).execute()

            messages = thread.get('messages', [])
            emails = []

            # Get last N messages
            for message in messages[-max_results:]:
                email_data = self._parse_message_payload(message)
                if email_data:
                    emails.append(email_data)

            return emails

        except HttpError as error:
            print(f"An error occurred fetching thread history: {error}")
            return []

    def _parse_message(self, message_id: str) -> Optional[Dict]:
        """
        Parse a Gmail message into a readable format.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            Dictionary with email metadata and body
        """
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()

            return self._parse_message_payload(message)

        except HttpError as error:
            print(f"An error occurred parsing message: {error}")
            return None

    def _parse_message_payload(self, message: Dict) -> Optional[Dict]:
        """
        Extract email data from Gmail message payload.
        
        Args:
            message: Gmail message object
        
        Returns:
            Dictionary with email data
        """
        try:
            headers = message['payload']['headers']
            body_text = self._extract_body(message['payload'])

            # Extract headers
            header_dict = {h['name']: h['value'] for h in headers}

            email_data = {
                'message_id': message['id'],
                'thread_id': message['threadId'],
                'from': header_dict.get('From', 'Unknown'),
                'subject': header_dict.get('Subject', '(No Subject)'),
                'to': header_dict.get('To', ''),
                'date': header_dict.get('Date', ''),
                'body': body_text,
                'snippet': message.get('snippet', ''),
            }

            return email_data

        except (KeyError, TypeError) as error:
            print(f"Error parsing message payload: {error}")
            return None

    def _extract_body(self, payload: Dict) -> str:
        """
        Extract readable text body from Gmail message payload.
        Handles both plain text and multipart messages.
        
        Args:
            payload: Gmail payload object
        
        Returns:
            Email body as string
        """
        parts = payload.get('parts', [])

        # If no parts, it's a simple message
        if not parts:
            if 'data' in payload['body']:
                import base64
                data = payload['body']['data']
                # Gmail uses URL-safe base64 encoding
                text = base64.urlsafe_b64decode(data).decode('utf-8')
                return text
            return ""

        # If parts exist, find the plain text part
        for part in parts:
            if part['mimeType'] == 'text/plain':
                if 'data' in part['body']:
                    import base64
                    data = part['body']['data']
                    text = base64.urlsafe_b64decode(data).decode('utf-8')
                    return text

        # Fallback: return empty string if no plain text found
        return ""

    def mark_as_read(self, message_id: str) -> bool:
        """
        Mark a message as read.
        Note: This modifies email, use sparingly.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.service.users().messages().modify(
                userId='me',
                id=message_id,
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            return True
        except HttpError as error:
            print(f"Error marking message as read: {error}")
            return False
