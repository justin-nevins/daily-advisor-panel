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
- Zep memory integration assessed (see `docs/zep-integration-plan.md`)

## Next Steps
1. **Memory Feature:** Decide on user identity strategy (session-based vs accounts vs UUID)
2. **Memory Feature:** If proceeding with Zep, add session management and async patterns
3. Test voice input/output on deployed site
4. Build landing page for public launch

## Last Session
**Date:** 2025-12-09
- Created Zep Cloud viability assessment for persistent user memory
- Researched temporal knowledge graph architecture (Graphiti)
- Documented architecture gaps: session isolation, user/session ID, async patterns
- Added `docs/zep-integration-plan.md` with implementation phases
