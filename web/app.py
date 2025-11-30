from __future__ import annotations
"""
Web interface for Daily Advisor Panel.
Simple FastAPI app with password protection.
"""

import os
import sys
from pathlib import Path

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI, Request, Form, Depends, HTTPException, status
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import secrets

from src.config import config, validate_config
from src.panel import get_panel
from src.advisors import ADVISOR_NAMES

app = FastAPI(title="Daily Advisor Panel")

# Session middleware for auth
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", secrets.token_hex(32))
)

# Templates
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

# Get password from env
ACCESS_PASSWORD = os.getenv("ACCESS_PASSWORD", "advisor123")


def get_current_user(request: Request):
    """Check if user is authenticated."""
    if not request.session.get("authenticated"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated"
        )
    return True


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page - redirects to login or chat."""
    if request.session.get("authenticated"):
        return RedirectResponse(url="/chat", status_code=302)
    return RedirectResponse(url="/login", status_code=302)


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, error: str = None):
    """Login page."""
    return templates.TemplateResponse("login.html", {
        "request": request,
        "error": error
    })


@app.post("/login")
async def login(request: Request, password: str = Form(...)):
    """Handle login."""
    if password == ACCESS_PASSWORD:
        request.session["authenticated"] = True
        return RedirectResponse(url="/chat", status_code=302)
    return RedirectResponse(url="/login?error=Invalid+password", status_code=302)


@app.get("/logout")
async def logout(request: Request):
    """Logout."""
    request.session.clear()
    return RedirectResponse(url="/login", status_code=302)


@app.get("/chat", response_class=HTMLResponse)
async def chat_page(request: Request):
    """Main chat interface."""
    if not request.session.get("authenticated"):
        return RedirectResponse(url="/login", status_code=302)

    return templates.TemplateResponse("chat.html", {
        "request": request,
        "advisors": ADVISOR_NAMES
    })


@app.post("/api/ask")
async def ask(request: Request):
    """API endpoint for asking questions."""
    if not request.session.get("authenticated"):
        raise HTTPException(status_code=401, detail="Not authenticated")

    data = await request.json()
    query = data.get("query", "").strip()
    advisor_id = data.get("advisor")  # Optional: force specific advisor

    if not query:
        raise HTTPException(status_code=400, detail="Query is required")

    panel = get_panel()

    try:
        if advisor_id:
            response = panel.consult_specific_advisor(
                advisor_id=advisor_id,
                user_query=query,
                include_voice=False
            )
            routing_info = {"advisor": advisor_id, "confidence": 1.0}
        else:
            result = panel.consult(
                user_query=query,
                include_voice=False,
                include_secondary=False
            )
            response = result.primary_response
            routing_info = {
                "advisor": result.routing.primary_advisor,
                "confidence": result.routing.confidence,
                "reasoning": result.routing.reasoning
            }

        return JSONResponse({
            "success": True,
            "advisor_name": response.advisor_name,
            "advisor_id": response.advisor_id,
            "content": response.content,
            "routing": routing_info
        })
    except Exception as e:
        return JSONResponse({
            "success": False,
            "error": str(e)
        }, status_code=500)


@app.get("/api/advisors")
async def list_advisors(request: Request):
    """List all available advisors."""
    if not request.session.get("authenticated"):
        raise HTTPException(status_code=401, detail="Not authenticated")

    return JSONResponse({
        "advisors": [
            {"id": k, "name": v} for k, v in ADVISOR_NAMES.items()
        ]
    })


@app.post("/api/clear")
async def clear_history(request: Request):
    """Clear conversation history."""
    if not request.session.get("authenticated"):
        raise HTTPException(status_code=401, detail="Not authenticated")

    panel = get_panel()
    panel.clear_history()
    return JSONResponse({"success": True})


@app.post("/api/speak")
async def speak(request: Request):
    """Convert text to speech using ElevenLabs."""
    if not request.session.get("authenticated"):
        raise HTTPException(status_code=401, detail="Not authenticated")

    data = await request.json()
    text = data.get("text", "").strip()
    advisor_id = data.get("advisor_id", "stoic")

    if not text:
        raise HTTPException(status_code=400, detail="Text is required")

    try:
        from src.voice import get_voice_engine
        voice_engine = get_voice_engine()
        audio_bytes = voice_engine.text_to_speech(text, advisor_id)

        if audio_bytes:
            from fastapi.responses import Response
            return Response(
                content=audio_bytes,
                media_type="audio/mpeg"
            )
        else:
            raise HTTPException(status_code=500, detail="Failed to generate audio")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn

    errors = validate_config()
    if errors:
        print("Configuration errors:")
        for error in errors:
            print(f"  - {error}")
        print("\nPlease set up your .env file.")
        sys.exit(1)

    print(f"Starting server at http://localhost:8000")
    print(f"Password: {ACCESS_PASSWORD}")
    uvicorn.run(app, host="0.0.0.0", port=8000)
