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
- do-stoic API deployment (api.nevins.cloud, port 8001) retired 2026-12-14; see PROJECT_LOG.md (Plane LIFE-49)
- Deployed to Railway: https://web-production-8ed2af.up.railway.app
- Web interface complete with voice I/O
- Password protection enabled
- 8 advisors with RAG content ready
- Zep memory integration assessed (see `docs/zep-integration-plan.md`)

## Next Steps
1. **Customer Discovery:** Conduct "Cycle of 5" interviews with early adopters
2. **Positioning Clarity:** Product is productivity tool with coaching elements (not coaching replacement) - advises based on emails/calendar data
3. **Memory Feature:** Decide on user identity strategy (session-based vs accounts vs UUID)
4. **Memory Feature:** If proceeding with Zep, add session management and async patterns
5. Build landing page for public launch

## Early Adopter Profiles (Validated 2025-12-10)
Target users who pay for productivity tools (Superhuman, Notion, calendar apps) and want context-aware preparation—not coaching seekers.
1. **Startup Founders/CEOs** (10-100 employees) - calendar chaos, need daily briefings
2. **Operations Leaders/Chiefs of Staff** (50-500 employees) - cross-functional complexity
3. **Account Executives/Sales Leaders** (50-1000 employees) - need meeting context

## Last Session
**Date:** 2025-12-10
- Crafted Early Adopter Persona: executives/founders with 30+ min commute who want productive mornings
- Identified top 3 early adopter profiles with LinkedIn targeting criteria
- Clarified product positioning: productivity tool that advises based on emails/calendar (not a coaching replacement)
- Key insight: target people who pay for productivity tools, not coaching
