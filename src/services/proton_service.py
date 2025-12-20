"""
Protonmail service via Protonmail Bridge IMAP.
Handles email operations through local Bridge connection.

Requirements:
- Protonmail paid account (Plus, Unlimited, etc.)
- Protonmail Bridge running locally
- Bridge IMAP port: 1143 (default)
- Bridge SMTP port: 1025 (default)
"""

from __future__ import annotations
import imaplib
import smtplib
import email
from email.header import decode_header
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Optional
from datetime import datetime
import os


class ProtonMailService:
    """
    Protonmail service using Bridge IMAP/SMTP.

    Protonmail Bridge creates a local IMAP/SMTP server that decrypts
    emails on-the-fly, allowing standard email clients to connect.
    """

    def __init__(self, user_id: str = "default"):
        self.user_id = user_id
        self.host = os.getenv("PROTON_BRIDGE_HOST", "127.0.0.1")
        self.imap_port = int(os.getenv("PROTON_BRIDGE_IMAP_PORT", "1143"))
        self.smtp_port = int(os.getenv("PROTON_BRIDGE_SMTP_PORT", "1025"))
        self.email = os.getenv("PROTON_EMAIL", "")
        self.bridge_password = os.getenv("PROTON_BRIDGE_PASSWORD", "")
        self._imap = None

    def _connect_imap(self) -> imaplib.IMAP4:
        """Connect to Bridge IMAP server."""
        if self._imap:
            return self._imap

        if not self.email or not self.bridge_password:
            raise ValueError(
                "Protonmail not configured. Set PROTON_EMAIL and PROTON_BRIDGE_PASSWORD"
            )

        self._imap = imaplib.IMAP4(self.host, self.imap_port)
        self._imap.starttls()
        self._imap.login(self.email, self.bridge_password)
        return self._imap

    def disconnect(self):
        """Disconnect from IMAP server."""
        if self._imap:
            try:
                self._imap.logout()
            except:
                pass
            self._imap = None

    async def list_messages(
        self,
        folder: str = "INBOX",
        max_results: int = 50,
        query: str = "ALL"
    ) -> List[Dict]:
        """
        List messages from a folder.

        Args:
            folder: IMAP folder name (INBOX, Sent, Archive, etc.)
            max_results: Maximum messages to return
            query: IMAP search query (ALL, UNSEEN, FLAGGED, etc.)

        Returns:
            List of message summaries
        """
        try:
            imap = self._connect_imap()
            imap.select(folder, readonly=True)

            # Search for messages
            _, data = imap.search(None, query)
            message_ids = data[0].split()

            # Get latest messages (reverse order)
            message_ids = message_ids[-max_results:][::-1]

            messages = []
            for msg_id in message_ids:
                msg_data = await self._fetch_message_summary(imap, msg_id)
                if msg_data:
                    messages.append(msg_data)

            return messages

        except Exception as e:
            raise RuntimeError(f"Error listing Protonmail messages: {str(e)}")

    async def _fetch_message_summary(
        self,
        imap: imaplib.IMAP4,
        msg_id: bytes
    ) -> Optional[Dict]:
        """Fetch message summary (headers + snippet)."""
        try:
            # Fetch headers and first part of body
            _, msg_data = imap.fetch(msg_id, "(RFC822.HEADER BODY.PEEK[TEXT]<0.500>)")

            if not msg_data or not msg_data[0]:
                return None

            # Parse headers
            header_data = msg_data[0][1] if isinstance(msg_data[0], tuple) else msg_data[0]
            headers = email.message_from_bytes(header_data)

            # Decode subject
            subject = self._decode_header(headers.get("Subject", ""))

            # Get snippet from body preview
            snippet = ""
            if len(msg_data) > 1 and msg_data[1]:
                body_preview = msg_data[1][1] if isinstance(msg_data[1], tuple) else b""
                if isinstance(body_preview, bytes):
                    try:
                        snippet = body_preview.decode("utf-8", errors="ignore")[:200]
                    except:
                        snippet = ""

            # Check if unread
            _, flags_data = imap.fetch(msg_id, "(FLAGS)")
            flags = flags_data[0].decode() if flags_data and flags_data[0] else ""
            is_unread = "\\Seen" not in flags

            return {
                "id": msg_id.decode(),
                "from": self._decode_header(headers.get("From", "")),
                "to": self._decode_header(headers.get("To", "")),
                "subject": subject,
                "date": headers.get("Date", ""),
                "snippet": snippet.strip()[:150],
                "is_unread": is_unread,
                "labels": ["INBOX"] if is_unread else ["INBOX", "READ"]
            }

        except Exception as e:
            print(f"Error fetching message {msg_id}: {e}")
            return None

    async def get_message(self, message_id: str) -> Optional[Dict]:
        """
        Get full message details.

        Args:
            message_id: IMAP message ID

        Returns:
            Full message details including body
        """
        try:
            imap = self._connect_imap()
            imap.select("INBOX", readonly=True)

            _, msg_data = imap.fetch(message_id.encode(), "(RFC822)")

            if not msg_data or not msg_data[0]:
                return None

            raw_email = msg_data[0][1]
            msg = email.message_from_bytes(raw_email)

            return {
                "id": message_id,
                "from": self._decode_header(msg.get("From", "")),
                "to": self._decode_header(msg.get("To", "")),
                "subject": self._decode_header(msg.get("Subject", "")),
                "date": msg.get("Date", ""),
                "body": self._get_body(msg),
                "labels": []
            }

        except Exception as e:
            raise RuntimeError(f"Error fetching message {message_id}: {str(e)}")

    async def get_thread(self, thread_id: str) -> Optional[Dict]:
        """
        Get email thread by searching for related messages.

        Note: IMAP doesn't have native thread support like Gmail API.
        This searches for messages with the same subject line.

        Args:
            thread_id: Initial message ID

        Returns:
            Thread with related messages
        """
        try:
            # Get the initial message to find subject
            initial = await self.get_message(thread_id)
            if not initial:
                return None

            subject = initial["subject"]
            # Remove Re: Fwd: prefixes for search
            clean_subject = subject
            for prefix in ["Re: ", "RE: ", "Fwd: ", "FWD: ", "Fw: "]:
                clean_subject = clean_subject.replace(prefix, "")

            imap = self._connect_imap()
            imap.select("INBOX", readonly=True)

            # Search for messages with similar subject
            _, data = imap.search(None, f'SUBJECT "{clean_subject}"')
            message_ids = data[0].split()

            messages = []
            for msg_id in message_ids[-10:]:  # Limit to 10 related messages
                msg = await self.get_message(msg_id.decode())
                if msg:
                    messages.append(msg)

            # Sort by date
            messages.sort(key=lambda x: x.get("date", ""))

            return {
                "id": thread_id,
                "snippet": initial.get("snippet", ""),
                "messages": messages
            }

        except Exception as e:
            raise RuntimeError(f"Error fetching thread: {str(e)}")

    async def send_message(
        self,
        to: str,
        subject: str,
        body: str,
        reply_to_id: Optional[str] = None
    ) -> Optional[Dict]:
        """
        Send an email via Bridge SMTP.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body (plain text)
            reply_to_id: Optional message ID to reply to

        Returns:
            Sent message info
        """
        try:
            if not self.email or not self.bridge_password:
                raise ValueError("Protonmail not configured")

            msg = MIMEText(body)
            msg["From"] = self.email
            msg["To"] = to
            msg["Subject"] = subject
            msg["Date"] = email.utils.formatdate(localtime=True)

            # Connect to SMTP
            with smtplib.SMTP(self.host, self.smtp_port) as smtp:
                smtp.starttls()
                smtp.login(self.email, self.bridge_password)
                smtp.send_message(msg)

            return {
                "status": "sent",
                "to": to,
                "subject": subject,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            raise RuntimeError(f"Error sending message: {str(e)}")

    async def create_draft(
        self,
        to: str,
        subject: str,
        body: str
    ) -> Optional[Dict]:
        """
        Create a draft email.

        Note: IMAP draft creation appends to Drafts folder.

        Args:
            to: Recipient email address
            subject: Email subject
            body: Email body

        Returns:
            Draft info
        """
        try:
            imap = self._connect_imap()

            msg = MIMEText(body)
            msg["From"] = self.email
            msg["To"] = to
            msg["Subject"] = subject
            msg["Date"] = email.utils.formatdate(localtime=True)

            # Append to Drafts folder
            imap.append(
                "Drafts",
                "\\Draft",
                None,
                msg.as_bytes()
            )

            return {
                "status": "draft_created",
                "to": to,
                "subject": subject,
                "timestamp": datetime.now().isoformat()
            }

        except Exception as e:
            raise RuntimeError(f"Error creating draft: {str(e)}")

    def _decode_header(self, value: str) -> str:
        """Decode email header value."""
        if not value:
            return ""

        decoded_parts = decode_header(value)
        result = []

        for part, encoding in decoded_parts:
            if isinstance(part, bytes):
                result.append(part.decode(encoding or "utf-8", errors="ignore"))
            else:
                result.append(part)

        return "".join(result)

    def _get_body(self, msg: email.message.Message) -> str:
        """Extract message body, preferring plain text."""
        if msg.is_multipart():
            for part in msg.walk():
                content_type = part.get_content_type()
                content_disposition = str(part.get("Content-Disposition", ""))

                # Skip attachments
                if "attachment" in content_disposition:
                    continue

                if content_type == "text/plain":
                    payload = part.get_payload(decode=True)
                    if payload:
                        return payload.decode("utf-8", errors="ignore")

            # Fallback to HTML if no plain text
            for part in msg.walk():
                if part.get_content_type() == "text/html":
                    payload = part.get_payload(decode=True)
                    if payload:
                        return payload.decode("utf-8", errors="ignore")
        else:
            payload = msg.get_payload(decode=True)
            if payload:
                return payload.decode("utf-8", errors="ignore")

        return ""


# Singleton instance
proton_service = ProtonMailService()
