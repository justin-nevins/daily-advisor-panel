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
- **NEW:** Session-aware foundation on `feature/memory-system` branch (not merged to master)

## Next Steps
1. **Zep Integration:** Implement actual Zep SDK integration using the new session-aware foundation
2. **Future Integrations:** Gmail, Calendar, Outlook, Notion planned (implement after Zep)
3. Merge `feature/memory-system` to master when ready
4. Test voice input/output on deployed site
5. Build landing page for public launch

## Last Session
**Date:** 2025-12-09
- Created hybrid plan for Zep + future integrations (plan interfaces now, implement later)
- Added `UserContext` model (user_id, session_id) in config.py
- Added `ContextBlock` for extensible context injection in router.py
- Refactored panel.py to session-aware instances
- Updated API endpoints with optional user_id/session_id
- Created src/credentials.py stub interface for future OAuth
- Fixed pre-existing test failures (55/55 tests pass)
- Branch `feature/memory-system` pushed to GitHub
