"""
Protonmail API endpoints.
Provides email summary, drafting, and thread viewing for Protonmail via Bridge.
"""

from __future__ import annotations
from typing import Optional, List, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime

from ..services.proton_service import ProtonMailService
from ..services.mock_memory import memory_service, MemoryType
from ..panel import get_panel
from ..config import UserContext

router = APIRouter(prefix="/api/proton", tags=["proton-email"])


# Request/Response Models
class ProtonDraftRequest(BaseModel):
    message_id: Optional[str] = None
    instructions: str
    advisor: Optional[str] = None
    user_id: Optional[str] = None


class ProtonEmailSummary(BaseModel):
    unread_count: int
    urgent: List[Dict]
    categories: Dict[str, int]
    last_sync: str
    source: str = "protonmail"


class ProtonDraftResponse(BaseModel):
    draft: str
    advisor_used: str
    notes: Optional[str] = None


class ProtonSendRequest(BaseModel):
    to: str
    subject: str
    body: str
    user_id: Optional[str] = None


@router.get("/status")
async def get_proton_status():
    """
    Check if Protonmail Bridge is configured and accessible.

    Returns configuration status (not connection test to avoid
    blocking on Bridge availability).
    """
    from ..config import config

    configured = bool(config.proton.email and config.proton.bridge_password)

    return {
        "configured": configured,
        "email": config.proton.email if configured else None,
        "bridge_host": config.proton.bridge_host,
        "bridge_imap_port": config.proton.bridge_imap_port,
        "bridge_smtp_port": config.proton.bridge_smtp_port,
        "note": "Ensure Protonmail Bridge is running locally" if configured else "Set PROTON_EMAIL and PROTON_BRIDGE_PASSWORD"
    }


@router.get("/summary")
async def get_proton_summary(user_id: Optional[str] = None) -> ProtonEmailSummary:
    """
    Returns Protonmail inbox summary with categorization.

    Query params:
    - user_id: User ID for multi-user support

    Response includes:
    - Unread count
    - Urgent emails
    - Category breakdown
    - Last sync timestamp
    """
    user_id = user_id or "default"

    try:
        proton = ProtonMailService(user_id)

        # Get unread messages
        unread_messages = await proton.list_messages(
            folder="INBOX",
            max_results=50,
            query="UNSEEN"
        )

        # Categorize emails
        urgent = []
        action_required = 0
        fyi = 0
        newsletters = 0

        for msg in unread_messages:
            # Simple urgency detection
            is_urgent = any(
                keyword in msg.get("subject", "").lower()
                for keyword in ["urgent", "asap", "important", "critical"]
            )

            if is_urgent:
                urgent.append({
                    "from": msg.get("from", ""),
                    "subject": msg.get("subject", ""),
                    "snippet": msg.get("snippet", "")
                })

            # Simple categorization
            sender = msg.get("from", "").lower()
            subject = msg.get("subject", "").lower()

            if any(word in subject for word in ["action", "review", "approve", "respond"]):
                action_required += 1
            elif any(word in sender for word in ["newsletter", "noreply", "notification"]):
                newsletters += 1
            else:
                fyi += 1

        proton.disconnect()

        # Store summary in memory
        await memory_service.remember(
            user_id=user_id,
            content=f"Protonmail summary: {len(unread_messages)} unread, {len(urgent)} urgent",
            type=MemoryType.SHORT_TERM,
            importance=0.6,
            metadata={"timestamp": datetime.now().isoformat(), "source": "protonmail"}
        )

        return ProtonEmailSummary(
            unread_count=len(unread_messages),
            urgent=urgent[:5],
            categories={
                "action_required": action_required,
                "fyi": fyi,
                "newsletters": newsletters
            },
            last_sync=datetime.now().isoformat()
        )

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching Protonmail summary: {str(e)}"
        )


@router.post("/draft")
async def draft_proton_email(request: ProtonDraftRequest) -> ProtonDraftResponse:
    """
    Use advisors to draft an email response for Protonmail.

    Request body:
    {
        "message_id": "123",  # Optional: message to reply to
        "instructions": "politely decline the meeting",
        "advisor": "optimizer",  # Optional: specific advisor
        "user_id": "user123"  # Optional
    }

    Response:
    {
        "draft": "Dear John, ...",
        "advisor_used": "optimizer",
        "notes": "Consider mentioning alternative times"
    }
    """
    user_id = request.user_id or "default"

    try:
        # Get email context if message_id provided
        email_context = ""
        if request.message_id:
            proton = ProtonMailService(user_id)
            msg = await proton.get_message(request.message_id)
            proton.disconnect()

            if msg:
                email_context = f"From: {msg['from']}\nSubject: {msg['subject']}\nBody: {msg['body']}"

        # Get memory context
        memory_context = await memory_service.get_context(user_id, limit=10)

        # Build advisor query
        query = f"""I need to draft an email response.

Instructions: {request.instructions}

Email Context:
{email_context}

Recent Context:
{memory_context}

Please draft a professional email response following these instructions."""

        # Get panel and consult advisor
        user_context = UserContext(user_id=user_id)
        panel = get_panel(user_context)

        if request.advisor:
            result = panel.consult_specific_advisor(
                advisor_id=request.advisor,
                user_query=query
            )
            advisor_used = request.advisor
            draft_content = result.content
        else:
            result = panel.consult(user_query=query, include_secondary=False)
            advisor_used = result.routing.primary_advisor
            draft_content = result.primary_response.content

        # Store in memory
        await memory_service.remember(
            user_id=user_id,
            content=f"Drafted Protonmail with {advisor_used}: {request.instructions}",
            type=MemoryType.EPISODIC,
            importance=0.7,
            metadata={
                "advisor": advisor_used,
                "timestamp": datetime.now().isoformat(),
                "source": "protonmail"
            }
        )

        return ProtonDraftResponse(
            draft=draft_content,
            advisor_used=advisor_used,
            notes=f"Generated by {advisor_used} advisor"
        )

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error drafting email: {str(e)}"
        )


@router.get("/thread/{message_id}")
async def get_proton_thread(message_id: str, user_id: Optional[str] = None):
    """
    Get email thread with AI summary.

    Note: IMAP doesn't have native threading like Gmail.
    This finds related messages by subject matching.

    Path params:
    - message_id: IMAP message ID

    Query params:
    - user_id: User ID for multi-user support
    """
    user_id = user_id or "default"

    try:
        proton = ProtonMailService(user_id)
        thread = await proton.get_thread(message_id)
        proton.disconnect()

        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")

        # Generate AI summary
        thread_text = ""
        for msg in thread.get("messages", []):
            thread_text += f"From: {msg['from']}\nDate: {msg['date']}\nSubject: {msg['subject']}\n{msg.get('body', '')[:500]}\n\n"

        user_context = UserContext(user_id=user_id)
        panel = get_panel(user_context)

        summary_query = f"""Please summarize this email thread and identify key action items:

{thread_text}

Provide:
1. Brief summary (2-3 sentences)
2. Key action items (if any)
3. Important details to remember"""

        result = panel.consult_specific_advisor(
            advisor_id="chief-of-staff",
            user_query=summary_query
        )

        # Store in memory
        await memory_service.remember(
            user_id=user_id,
            content=f"Reviewed Protonmail thread: {thread.get('snippet', '')}",
            type=MemoryType.EPISODIC,
            importance=0.6,
            metadata={
                "message_id": message_id,
                "timestamp": datetime.now().isoformat(),
                "source": "protonmail"
            }
        )

        return {
            "thread": thread,
            "ai_summary": result.content,
            "analyzed_by": "chief-of-staff",
            "timestamp": datetime.now().isoformat()
        }

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching thread: {str(e)}"
        )


@router.get("/messages")
async def list_proton_messages(
    folder: str = "INBOX",
    limit: int = 20,
    unread_only: bool = False,
    user_id: Optional[str] = None
):
    """
    List messages from Protonmail.

    Query params:
    - folder: IMAP folder (INBOX, Sent, Archive, Drafts)
    - limit: Max messages to return (default 20)
    - unread_only: Only return unread messages
    - user_id: User ID for multi-user support
    """
    user_id = user_id or "default"

    try:
        proton = ProtonMailService(user_id)

        query = "UNSEEN" if unread_only else "ALL"
        messages = await proton.list_messages(
            folder=folder,
            max_results=limit,
            query=query
        )

        proton.disconnect()

        return {
            "messages": messages,
            "count": len(messages),
            "folder": folder,
            "source": "protonmail"
        }

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing messages: {str(e)}"
        )


@router.get("/message/{message_id}")
async def get_proton_message(message_id: str, user_id: Optional[str] = None):
    """
    Get full message details.

    Path params:
    - message_id: IMAP message ID

    Query params:
    - user_id: User ID for multi-user support
    """
    user_id = user_id or "default"

    try:
        proton = ProtonMailService(user_id)
        message = await proton.get_message(message_id)
        proton.disconnect()

        if not message:
            raise HTTPException(status_code=404, detail="Message not found")

        return message

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching message: {str(e)}"
        )


@router.post("/send")
async def send_proton_email(request: ProtonSendRequest):
    """
    Send an email via Protonmail Bridge.

    Request body:
    {
        "to": "recipient@example.com",
        "subject": "Hello",
        "body": "Email content...",
        "user_id": "user123"  # Optional
    }
    """
    user_id = request.user_id or "default"

    try:
        proton = ProtonMailService(user_id)
        result = await proton.send_message(
            to=request.to,
            subject=request.subject,
            body=request.body
        )
        proton.disconnect()

        # Store in memory
        await memory_service.remember(
            user_id=user_id,
            content=f"Sent Protonmail to {request.to}: {request.subject}",
            type=MemoryType.EPISODIC,
            importance=0.7,
            metadata={
                "to": request.to,
                "subject": request.subject,
                "timestamp": datetime.now().isoformat(),
                "source": "protonmail"
            }
        )

        return result

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error sending email: {str(e)}"
        )


@router.post("/draft/save")
async def save_proton_draft(request: ProtonSendRequest):
    """
    Save a draft email to Protonmail Drafts folder.

    Request body:
    {
        "to": "recipient@example.com",
        "subject": "Hello",
        "body": "Email content...",
        "user_id": "user123"  # Optional
    }
    """
    user_id = request.user_id or "default"

    try:
        proton = ProtonMailService(user_id)
        result = await proton.create_draft(
            to=request.to,
            subject=request.subject,
            body=request.body
        )
        proton.disconnect()

        return result

    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error saving draft: {str(e)}"
        )
