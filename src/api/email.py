"""
Email API endpoints.
Provides email summary, drafting, and thread viewing functionality.
"""

from __future__ import annotations
from typing import Optional, List, Dict
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from datetime import datetime

from ..services.gmail_service import GmailService
from ..services.mock_memory import memory_service, MemoryType
from ..panel import get_panel
from ..config import UserContext

router = APIRouter(prefix="/api/email", tags=["email"])


# Request/Response Models
class DraftRequest(BaseModel):
    email_id: Optional[str] = None
    thread_id: Optional[str] = None
    instructions: str
    advisor: Optional[str] = None
    user_id: Optional[str] = None


class EmailSummary(BaseModel):
    unread_count: int
    urgent: List[Dict]
    categories: Dict[str, int]
    last_sync: str


class DraftResponse(BaseModel):
    draft: str
    advisor_used: str
    notes: Optional[str] = None


@router.get("/summary")
async def get_email_summary(user_id: Optional[str] = None) -> EmailSummary:
    """
    Returns email inbox summary with categorization.
    
    Query params:
    - user_id: User ID for multi-user support
    
    Response includes:
    - Unread count
    - Urgent emails
    - Category breakdown (action_required, fyi, newsletters)
    - Last sync timestamp
    """
    user_id = user_id or "default"
    
    try:
        gmail = GmailService(user_id)
        
        # Get unread messages
        unread_messages = await gmail.list_messages(max_results=50, query='is:unread')
        
        # Categorize emails
        urgent = []
        action_required = 0
        fyi = 0
        newsletters = 0
        
        for msg in unread_messages:
            # Simple urgency detection (can be enhanced with AI)
            is_urgent = any(keyword in msg.get('subject', '').lower() 
                          for keyword in ['urgent', 'asap', 'important', 'critical'])
            
            if is_urgent:
                urgent.append({
                    'from': msg.get('from', ''),
                    'subject': msg.get('subject', ''),
                    'snippet': msg.get('snippet', '')
                })
            
            # Simple categorization
            sender = msg.get('from', '').lower()
            subject = msg.get('subject', '').lower()
            
            if any(word in subject for word in ['action', 'review', 'approve', 'respond']):
                action_required += 1
            elif any(word in sender for word in ['newsletter', 'noreply', 'notification']):
                newsletters += 1
            else:
                fyi += 1
        
        # Store summary in memory
        await memory_service.remember(
            user_id=user_id,
            content=f"Email summary: {len(unread_messages)} unread, {len(urgent)} urgent",
            type=MemoryType.SHORT_TERM,
            importance=0.6,
            metadata={'timestamp': datetime.now().isoformat()}
        )
        
        return EmailSummary(
            unread_count=len(unread_messages),
            urgent=urgent[:5],  # Top 5 urgent
            categories={
                'action_required': action_required,
                'fyi': fyi,
                'newsletters': newsletters
            },
            last_sync=datetime.now().isoformat()
        )
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching email summary: {str(e)}")



@router.post("/draft")
async def draft_email(request: DraftRequest) -> DraftResponse:
    """
    Use advisors to draft an email response.
    
    Request body:
    {
        "email_id": "abc123",  # Optional: specific email to reply to
        "thread_id": "thread123",  # Optional: thread context
        "instructions": "politely decline the meeting",
        "advisor": "optimizer",  # Optional: specific advisor (auto-routes if not specified)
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
        # Get email context if email_id provided
        email_context = ""
        if request.email_id or request.thread_id:
            gmail = GmailService(user_id)
            
            if request.thread_id:
                thread = await gmail.get_thread(request.thread_id)
                if thread:
                    email_context = f"Thread context:\n"
                    for msg in thread.get('messages', []):
                        email_context += f"From: {msg['from']}\nSubject: {msg['subject']}\n{msg['snippet']}\n\n"
            elif request.email_id:
                msg = await gmail.get_message(request.email_id)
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
            # Use specific advisor
            result = panel.consult_specific_advisor(
                advisor_id=request.advisor,
                user_query=query
            )
            advisor_used = request.advisor
            draft_content = result.content
        else:
            # Auto-route to best advisor
            result = panel.consult(user_query=query, include_secondary=False)
            advisor_used = result.routing.primary_advisor
            draft_content = result.primary_response.content
        
        # Store in memory
        await memory_service.remember(
            user_id=user_id,
            content=f"Drafted email with {advisor_used}: {request.instructions}",
            type=MemoryType.EPISODIC,
            importance=0.7,
            metadata={
                'advisor': advisor_used,
                'timestamp': datetime.now().isoformat()
            }
        )
        
        return DraftResponse(
            draft=draft_content,
            advisor_used=advisor_used,
            notes=f"Generated by {advisor_used} advisor"
        )
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error drafting email: {str(e)}")



@router.get("/thread/{thread_id}")
async def get_thread(thread_id: str, user_id: Optional[str] = None):
    """
    Get full email thread with AI summary.
    
    Path params:
    - thread_id: Gmail thread ID
    
    Query params:
    - user_id: User ID for multi-user support
    
    Response includes:
    - Thread messages
    - AI-generated summary
    - Key action items
    """
    user_id = user_id or "default"
    
    try:
        gmail = GmailService(user_id)
        thread = await gmail.get_thread(thread_id)
        
        if not thread:
            raise HTTPException(status_code=404, detail="Thread not found")
        
        # Generate AI summary using advisors
        thread_text = ""
        for msg in thread.get('messages', []):
            thread_text += f"From: {msg['from']}\nDate: {msg['date']}\nSubject: {msg['subject']}\n{msg['snippet']}\n\n"
        
        # Get summary from advisor
        user_context = UserContext(user_id=user_id)
        panel = get_panel(user_context)
        
        summary_query = f"""Please summarize this email thread and identify key action items:

{thread_text}

Provide:
1. Brief summary (2-3 sentences)
2. Key action items (if any)
3. Important details to remember"""
        
        result = panel.consult_specific_advisor(
            advisor_id="chief-of-staff",  # Chief of Staff for action-oriented summaries
            user_query=summary_query
        )
        
        # Store in memory
        await memory_service.remember(
            user_id=user_id,
            content=f"Reviewed thread: {thread.get('snippet', '')}",
            type=MemoryType.EPISODIC,
            importance=0.6,
            metadata={
                'thread_id': thread_id,
                'timestamp': datetime.now().isoformat()
            }
        )
        
        return {
            'thread': thread,
            'ai_summary': result.content,
            'analyzed_by': 'chief-of-staff',
            'timestamp': datetime.now().isoformat()
        }
        
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e))
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching thread: {str(e)}")
