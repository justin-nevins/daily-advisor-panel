# Daily Advisor Panel - Claude Instructions

## Setup
**Type:** Code - Python Application
**Location:** `/home/nostep/projects/daily-advisor-panel/`
**VCS:** GitHub (SSH)
**Repository:** git@github.com:Cato-Pine/daily-advisor-panel.git
**Branch:** master

## Before Starting
1. Pull latest: `cd /home/nostep/projects/daily-advisor-panel && git pull origin master`
2. Activate venv if exists: `source venv/bin/activate`
3. Check tests: `pytest tests/`

## Tech Stack
- Python 3
- pytest for testing

## Key Files
- `advisors/` - Advisor modules
- `data/` - Configuration data
- `tests/` - Test suite
- `.env` - Environment variables

## Current Status
- Deployed to Railway: https://web-production-8ed2af.up.railway.app
- Web interface complete with voice I/O
- Password protection enabled
- 8 advisors with RAG content ready

## Next Steps
1. Add env vars in Railway (OPENAI_API_KEY, ELEVENLABS_API_KEY, ACCESS_PASSWORD, SESSION_SECRET)
2. Test voice input/output on deployed site
3. Build landing page for public launch

## Last Session
**Date:** 2025-12-05
- Deployed to Railway successfully
- Added Procfile, railway.json, web dependencies
- Fixed branch name in instructions (main → master)
