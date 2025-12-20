"""
Gmail API service wrapper.
Handles Gmail API operations with automatic token refresh.
"""

from __future__ import annotations
from typing import List, Dict, Optional
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import json
import base64
from email.mime.text import MIMEText
from pathlib import Path
import os

# Token storage path
TOKEN_DIR = Path.home() / ".dap" / "tokens"
TOKEN_DIR.mkdir(parents=True, exist_ok=True)

SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose'
]


class GmailService:
    """Gmail API service with token refresh handling."""
    
    def __init__(self, user_id: str = "default"):
        self.user_id = user_id
        self.token_path = TOKEN_DIR / f"gmail_{user_id}.json"
        self._service = None
    
    def _get_credentials(self) -> Optional[Credentials]:
        """Get and refresh credentials if needed."""
        if not self.token_path.exists():
            return None
        
        token_data = json.loads(self.token_path.read_text())
        creds = Credentials.from_authorized_user_info(token_data, SCOPES)
        
        # Refresh token if expired
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
            # Save refreshed token
            token_data.update({
                'token': creds.token,
                'refresh_token': creds.refresh_token,
            })
            self.token_path.write_text(json.dumps(token_data))
        
        return creds
    
    def _get_service(self):
        """Get Gmail API service instance."""
        if self._service:
            return self._service
        
        creds = self._get_credentials()
        if not creds:
            raise ValueError(f"No valid credentials for user {self.user_id}. Please authorize first.")
        
        self._service = build('gmail', 'v1', credentials=creds)
        return self._service

    
    async def list_messages(self, max_results: int = 100, query: str = '') -> List[Dict]:
        """
        List messages from inbox.
        
        Args:
            max_results: Maximum number of messages to return
            query: Gmail search query (e.g., 'is:unread', 'from:user@example.com')
        
        Returns:
            List of message summaries with id, threadId, snippet, etc.
        """
        try:
            service = self._get_service()
            results = service.users().messages().list(
                userId='me',
                maxResults=max_results,
                q=query
            ).execute()
            
            messages = results.get('messages', [])
            
            # Fetch full details for each message
            detailed_messages = []
            for msg in messages:
                msg_detail = await self.get_message(msg['id'])
                if msg_detail:
                    detailed_messages.append(msg_detail)
            
            return detailed_messages
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    async def get_message(self, message_id: str) -> Optional[Dict]:
        """
        Get full message details.
        
        Args:
            message_id: Gmail message ID
        
        Returns:
            Message details including headers, body, etc.
        """
        try:
            service = self._get_service()
            message = service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            # Extract useful information
            headers = {h['name']: h['value'] for h in message['payload'].get('headers', [])}
            
            return {
                'id': message['id'],
                'thread_id': message['threadId'],
                'snippet': message.get('snippet', ''),
                'from': headers.get('From', ''),
                'to': headers.get('To', ''),
                'subject': headers.get('Subject', ''),
                'date': headers.get('Date', ''),
                'body': self._get_message_body(message['payload']),
                'labels': message.get('labelIds', [])
            }
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
    
    def _get_message_body(self, payload: Dict) -> str:
        """Extract message body from payload."""
        if 'parts' in payload:
            parts = payload['parts']
            for part in parts:
                if part['mimeType'] == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        return base64.urlsafe_b64decode(data).decode('utf-8')
                elif part['mimeType'] == 'text/html':
                    data = part['body'].get('data', '')
                    if data:
                        return base64.urlsafe_b64decode(data).decode('utf-8')
        else:
            data = payload['body'].get('data', '')
            if data:
                return base64.urlsafe_b64decode(data).decode('utf-8')
        return ''

    
    async def get_thread(self, thread_id: str) -> Optional[Dict]:
        """
        Get full email thread.
        
        Args:
            thread_id: Gmail thread ID
        
        Returns:
            Thread with all messages
        """
        try:
            service = self._get_service()
            thread = service.users().threads().get(
                userId='me',
                id=thread_id,
                format='full'
            ).execute()
            
            messages = []
            for msg in thread.get('messages', []):
                headers = {h['name']: h['value'] for h in msg['payload'].get('headers', [])}
                messages.append({
                    'id': msg['id'],
                    'from': headers.get('From', ''),
                    'to': headers.get('To', ''),
                    'subject': headers.get('Subject', ''),
                    'date': headers.get('Date', ''),
                    'snippet': msg.get('snippet', ''),
                    'body': self._get_message_body(msg['payload'])
                })
            
            return {
                'id': thread['id'],
                'snippet': thread.get('snippet', ''),
                'messages': messages
            }
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
    
    async def send_message(self, to: str, subject: str, body: str) -> Optional[Dict]:
        """
        Send an email message.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)
        
        Returns:
            Sent message details
        """
        try:
            service = self._get_service()
            
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject
            
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            sent_message = service.users().messages().send(
                userId='me',
                body={'raw': raw}
            ).execute()
            
            return sent_message
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
    
    async def create_draft(self, to: str, subject: str, body: str) -> Optional[Dict]:
        """
        Create a draft email.
        
        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)
        
        Returns:
            Draft details
        """
        try:
            service = self._get_service()
            
            message = MIMEText(body)
            message['to'] = to
            message['subject'] = subject
            
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            draft = service.users().drafts().create(
                userId='me',
                body={'message': {'raw': raw}}
            ).execute()
            
            return draft
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return None
