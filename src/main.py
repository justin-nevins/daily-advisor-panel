"""
FastAPI server for Daily Advisor Panel.
Exposes the advisory panel as a REST API.
"""

from __future__ import annotations
from typing import Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from .config import UserContext
from .panel import get_panel, clear_session
from .advisors import ADVISOR_NAMES
from .voice import ELEVENLABS_AVAILABLE
from .api.gmail_auth import router as gmail_auth_router
from .api.email import router as email_router
from .api.proton import router as proton_router

# Create FastAPI app
app = FastAPI(
    title="Daily Advisor Panel",
    description="Executive advisory council powered by AI",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response Models
class ConsultRequest(BaseModel):
    query: str
    include_secondary: bool = False
    user_id: Optional[str] = None
    session_id: Optional[str] = None


class AdvisorResponse(BaseModel):
    advisor_id: str
    advisor_name: str
    content: str
    sources: list[str]


class ConsultResponse(BaseModel):
    routing: dict
    primary: AdvisorResponse
    secondary: Optional[AdvisorResponse] = None


class DirectConsultRequest(BaseModel):
    advisor_id: str
    query: str
    user_id: Optional[str] = None
    session_id: Optional[str] = None


class ClearRequest(BaseModel):
    user_id: Optional[str] = None
    session_id: Optional[str] = None


def _get_user_context(user_id: Optional[str], session_id: Optional[str]) -> Optional[UserContext]:
    """Create UserContext from request parameters if provided."""
    if user_id and session_id:
        return UserContext(user_id=user_id, session_id=session_id)
    return None


# Endpoints
@app.get("/")
async def root():
    """Health check and API info."""
    return {
        "status": "online",
        "service": "Daily Advisor Panel",
        "version": "1.0.0",
        "voice_enabled": ELEVENLABS_AVAILABLE
    }


@app.get("/advisors")
async def list_advisors():
    """List all available advisors."""
    council = ["philosopher", "diplomat", "visionary", "strategist", "general", "optimizer", "founder", "chief-of-staff"]
    experts = []  # Domain experts merged into council

    return {
        "council": [
            {"id": aid, "name": ADVISOR_NAMES.get(aid, aid), "type": "council"}
            for aid in council
        ],
        "domain_experts": [
            {"id": aid, "name": ADVISOR_NAMES.get(aid, aid), "type": "domain_expert"}
            for aid in experts
        ]
    }


@app.post("/consult", response_model=ConsultResponse)
async def consult(request: ConsultRequest):
    """
    Consult the advisory panel with a query.
    The Chief of Staff routes to the appropriate advisor(s).

    Optional user_id and session_id enable session-aware conversations.
    """
    try:
        user_context = _get_user_context(request.user_id, request.session_id)
        panel = get_panel(user_context)
        result = panel.consult(
            user_query=request.query,
            include_secondary=request.include_secondary
        )

        response = ConsultResponse(
            routing={
                "primary_advisor": result.routing.primary_advisor,
                "secondary_advisor": result.routing.secondary_advisor,
                "confidence": result.routing.confidence,
                "reasoning": result.routing.reasoning,
                "situation_type": result.routing.situation_type
            },
            primary=AdvisorResponse(
                advisor_id=result.routing.primary_advisor,
                advisor_name=result.primary_response.advisor_name,
                content=result.primary_response.content,
                sources=result.primary_response.sources or []
            )
        )

        if result.secondary_response:
            response.secondary = AdvisorResponse(
                advisor_id=result.routing.secondary_advisor,
                advisor_name=result.secondary_response.advisor_name,
                content=result.secondary_response.content,
                sources=result.secondary_response.sources or []
            )

        return response

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/consult/{advisor_id}")
async def consult_specific(advisor_id: str, request: DirectConsultRequest):
    """
    Bypass routing and consult a specific advisor directly.

    Optional user_id and session_id enable session-aware conversations.
    """
    if advisor_id not in ADVISOR_NAMES:
        raise HTTPException(
            status_code=404,
            detail=f"Advisor '{advisor_id}' not found. Use /advisors to list available advisors."
        )

    try:
        user_context = _get_user_context(request.user_id, request.session_id)
        panel = get_panel(user_context)
        result = panel.consult_specific_advisor(
            advisor_id=advisor_id,
            user_query=request.query
        )

        return AdvisorResponse(
            advisor_id=advisor_id,
            advisor_name=result.advisor_name,
            content=result.content,
            sources=result.sources or []
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/clear")
async def clear_history(request: Optional[ClearRequest] = None):
    """
    Clear conversation history.

    If user_id and session_id are provided, clears that specific session.
    Otherwise, clears the default shared panel.
    """
    if request and request.user_id and request.session_id:
        user_context = UserContext(user_id=request.user_id, session_id=request.session_id)
        clear_session(user_context)
    else:
        panel = get_panel()
        panel.clear_history()
    return {"status": "cleared"}



# Include sub-routers
app.include_router(gmail_auth_router)
app.include_router(email_router)
app.include_router(proton_router)


# Run with: uvicorn src.main:app --reload
