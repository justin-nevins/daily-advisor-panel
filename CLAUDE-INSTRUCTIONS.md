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
- Session-aware foundation on `feature/memory-system` branch
- **Part of Personal Command Center** - see orchestration docs

## Next Steps
1. **Gmail Integration:** See `~/projects/personal-command-center/workstreams/EMAIL.md`
2. Use MockMemoryService until ai-memory-system ready
3. Implement `/api/email/summary`, `/api/email/draft`, `/api/email/thread/{id}`
4. Test voice input/output on deployed site

## Last Session
**Date:** 2024-12-19
- Created `feature/command-center` branch for integration work
- Part of Personal Command Center orchestration
- Gmail integration workstream defined in orchestration docs

**Previous (2025-12-09):**
- Created hybrid plan for Zep + future integrations
- Added `UserContext` model, `ContextBlock` for extensible context
- Refactored panel.py to session-aware instances
- Branch `feature/memory-system` pushed to GitHub
