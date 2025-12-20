"""
Gmail OAuth authentication routes.
Handles OAuth flow for Gmail API access.
"""

from __future__ import annotations
from typing import Optional
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
import os
import json
from pathlib import Path

from ..config import config

router = APIRouter(prefix="/auth/gmail", tags=["gmail-auth"])

# OAuth scopes needed for Gmail API
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.compose'
]

# Token storage (in production, use database)
TOKEN_DIR = Path.home() / ".dap" / "tokens"
TOKEN_DIR.mkdir(parents=True, exist_ok=True)


def get_token_path(user_id: str) -> Path:
    """Get path to token file for a user."""
    return TOKEN_DIR / f"gmail_{user_id}.json"


def get_flow() -> Flow:
    """Create OAuth flow instance."""
    client_config = {
        "web": {
            "client_id": os.getenv("GMAIL_CLIENT_ID"),
            "client_secret": os.getenv("GMAIL_CLIENT_SECRET"),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [os.getenv("GMAIL_REDIRECT_URI", "http://localhost:8000/auth/gmail/callback")]
        }
    }
    
    flow = Flow.from_client_config(
        client_config,
        scopes=SCOPES,
        redirect_uri=os.getenv("GMAIL_REDIRECT_URI", "http://localhost:8000/auth/gmail/callback")
    )
    return flow


@router.get("/login")
async def gmail_login(user_id: Optional[str] = None):
    """
    Initiate Gmail OAuth flow.
    
    Query params:
    - user_id: Optional user ID to associate tokens with
    """
    if not os.getenv("GMAIL_CLIENT_ID") or not os.getenv("GMAIL_CLIENT_SECRET"):
        raise HTTPException(
            status_code=500,
            detail="Gmail OAuth not configured. Set GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET"
        )
    
    flow = get_flow()
    authorization_url, state = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent'
    )
    
    # Store state for verification (in production, use session/redis)
    state_file = TOKEN_DIR / f"state_{state}.json"
    state_file.write_text(json.dumps({"user_id": user_id or "default"}))
    
    return RedirectResponse(authorization_url)


@router.get("/callback")
async def gmail_callback(request: Request):
    """
    Handle OAuth callback from Google.
    Exchanges authorization code for access token.
    """
    # Get authorization code and state from query params
    code = request.query_params.get("code")
    state = request.query_params.get("state")
    error = request.query_params.get("error")
    
    if error:
        raise HTTPException(status_code=400, detail=f"OAuth error: {error}")
    
    if not code or not state:
        raise HTTPException(status_code=400, detail="Missing code or state parameter")
    
    # Retrieve user_id from state
    state_file = TOKEN_DIR / f"state_{state}.json"
    if not state_file.exists():
        raise HTTPException(status_code=400, detail="Invalid state parameter")
    
    state_data = json.loads(state_file.read_text())
    user_id = state_data.get("user_id", "default")
    
    # Exchange code for token
    flow = get_flow()
    flow.fetch_token(code=code)
    
    # Save credentials
    creds = flow.credentials
    token_data = {
        'token': creds.token,
        'refresh_token': creds.refresh_token,
        'token_uri': creds.token_uri,
        'client_id': creds.client_id,
        'client_secret': creds.client_secret,
        'scopes': creds.scopes
    }
    
    token_path = get_token_path(user_id)
    token_path.write_text(json.dumps(token_data))
    
    # Clean up state file
    state_file.unlink()
    
    return {
        "status": "success",
        "message": "Gmail authorization successful",
        "user_id": user_id
    }


@router.get("/status")
async def gmail_status(user_id: Optional[str] = None):
    """
    Check if Gmail is authorized for a user.
    """
    user_id = user_id or "default"
    token_path = get_token_path(user_id)
    
    if not token_path.exists():
        return {
            "authorized": False,
            "user_id": user_id
        }
    
    try:
        token_data = json.loads(token_path.read_text())
        creds = Credentials.from_authorized_user_info(token_data, SCOPES)
        
        # Check if credentials are valid
        if creds and creds.valid:
            return {
                "authorized": True,
                "user_id": user_id,
                "scopes": creds.scopes
            }
        elif creds and creds.expired and creds.refresh_token:
            return {
                "authorized": True,
                "user_id": user_id,
                "status": "token_expired_but_refreshable"
            }
        else:
            return {
                "authorized": False,
                "user_id": user_id,
                "reason": "invalid_credentials"
            }
    except Exception as e:
        return {
            "authorized": False,
            "user_id": user_id,
            "error": str(e)
        }


@router.post("/revoke")
async def gmail_revoke(user_id: Optional[str] = None):
    """
    Revoke Gmail access and delete stored tokens.
    """
    user_id = user_id or "default"
    token_path = get_token_path(user_id)
    
    if token_path.exists():
        token_path.unlink()
        return {
            "status": "success",
            "message": f"Gmail access revoked for user {user_id}"
        }
    
    return {
        "status": "success",
        "message": "No tokens found to revoke"
    }
