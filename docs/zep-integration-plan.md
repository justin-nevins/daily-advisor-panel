# Zep Integration Viability Assessment - Daily Advisor Panel

## Executive Summary

**Verdict: VIABLE with moderate refactoring required**

Zep Cloud is a good fit for adding persistent user memory to Daily Advisor Panel. The temporal knowledge graph approach directly addresses the "sentiment vs. explicit details" separation you need. However, your current architecture has gaps that must be addressed first.

---

## Current Architecture Gaps

| Gap | Current State | Required for Zep |
|-----|---------------|------------------|
| **Session Isolation** | Single global `AdvisoryPanel` instance shared by all requests | Per-user/session identity required |
| **User/Session ID** | None - no user tracking | Zep requires `user_id` and `session_id` (thread_id) |
| **Async Patterns** | Synchronous OpenAI client (`OpenAI()`) | Need `AsyncOpenAI()` + `AsyncZep()` for non-blocking writes |
| **Background Tasks** | Not used | Required for non-blocking memory writes |

---

## Zep Pricing Reality Check

| Tier | Cost | Episodes/Month | Fit |
|------|------|----------------|-----|
| **Free** | $0 | 1,000 | ~500 conversations (2 messages each) - testing only |
| **Flex** | $25/mo | 20,000 | ~10,000 conversations - reasonable for MVP |
| **Enterprise** | Custom | Unlimited | HIPAA, SOC2, VPC deployment |

**Episode = 1 message pair** (user + assistant). At 10 conversations/day = 300/month = comfortably in free tier for development.

---

## What Zep Actually Provides

From the whitepaper research:

```
User says: "Acme is annoying, meeting moved to Friday"
                    ↓
         Zep Graphiti Engine
                    ↓
┌─────────────────────────────────────────────────┐
│  ENTITIES (Nodes)           RELATIONSHIPS (Edges) │
│  ├─ User                    User --(annoyed_by)--> Acme │
│  ├─ Acme Corp               Meeting --(scheduled_for)--> Friday │
│  └─ Meeting                 valid_at: 2025-12-09 │
└─────────────────────────────────────────────────┘
```

**Key benefit**: When the router asks "what do we know about this user?", Zep returns structured context:
- Facts: "Meeting scheduled for Friday (as of Dec 9)"
- Relationships: "User is annoyed by Acme Corp"
- Temporal awareness: Old facts marked invalid when updated

---

## Implementation Plan

### Phase 1: Prerequisites (before Zep)

**1.1 Add User/Session Management**
- File: `src/panel.py`
- Change: Remove singleton pattern, accept `session_id` parameter
- Add: `user_id` and `session_id` to `ConsultRequest` model

**1.2 Convert to Async**
- Files: `src/panel.py`, `src/router.py`, `src/advisor_runner.py`
- Change: `OpenAI()` → `AsyncOpenAI()`, add `await` to API calls
- Reason: Required for BackgroundTasks to not block response

### Phase 2: Zep Integration

**2.1 Install SDK**
```
pip install zep-cloud
```

**2.2 Create Memory Service**
- New file: `src/memory.py`
- Implements: `ZepMemoryService` class with async read/write

**2.3 Background Write Pattern**
```python
# In src/api.py
from fastapi import BackgroundTasks
from src.memory import zep_memory

@app.post("/api/ask")
async def ask(request: AskRequest, background_tasks: BackgroundTasks):
    response = await panel.consult(...)

    # Non-blocking - happens after response sent
    background_tasks.add_task(
        zep_memory.save_exchange,
        user_id=request.user_id,
        session_id=request.session_id,
        user_message=request.message,
        assistant_message=response.content
    )
    return response
```

**2.4 Context Injection to Router**
- File: `src/router.py`
- Change: Fetch Zep context before routing decision
- Modify `CHIEF_OF_STAFF_PROMPT` to include `{zep_context}` block

### Phase 3: Dual Storage Architecture

Keep **both** systems:
- **Chroma/JSON (existing)**: Static advisor knowledge (quotes, frameworks)
- **Zep (new)**: Dynamic user state (preferences, relationships, facts)

```
User Query
    ↓
┌─────────────────────────────────┐
│ Fetch Zep User Context (async)  │ ← "User is stressed about Acme deadline"
└─────────────────────────────────┘
    ↓
Router (with Zep context)
    ↓
AdvisorRunner
    ├─ RAG: Static advisor knowledge (existing JSON indices)
    └─ Zep context: Injected into system prompt
    ↓
Response → BackgroundTask: Save to Zep
```

---

## Files to Modify

| File | Changes |
|------|---------|
| `requirements.txt` | Add `zep-cloud` |
| `src/config.py` | Add `ZEP_API_KEY` env var |
| `src/panel.py` | Remove singleton, add session_id param, convert to async |
| `src/router.py` | Convert to async, inject Zep context |
| `src/advisor_runner.py` | Convert to async |
| `src/api.py` | Add BackgroundTasks, user_id/session_id params |
| `web/app.py` | Pass session_id from web session to panel |
| **NEW** `src/memory.py` | ZepMemoryService class |

---

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Zep Cloud latency adds to response time | +200ms on reads | Fetch context in parallel with other ops |
| Free tier limit exceeded | Service degraded | Monitor usage, upgrade to Flex ($25/mo) |
| Async conversion breaks existing code | Regression bugs | Add tests before refactoring |
| Railway cold starts + Zep connection | Slow first request | Keep-alive or serverless edge |

---

## Decision Points

1. **User Identity**: How will users be identified?
   - Option A: Password-based (current) - use session ID as user ID
   - Option B: Add user accounts/login
   - Option C: Anonymous but persistent (localStorage UUID)

2. **Scope**: Full async conversion or minimal integration?
   - Full: Better performance, more work
   - Minimal: BackgroundTasks only for writes, reads stay sync

3. **Timeline**: When do you want memory active?
   - Zep Cloud is ready now (free tier for testing)
   - Self-hosted Graphiti requires more infrastructure

---

## Recommended Approach

**Start with Zep Cloud free tier** for rapid prototyping:

1. Add session management (minimal - use web session ID)
2. Create `src/memory.py` with Zep client
3. Add BackgroundTask writes (non-blocking)
4. Inject Zep context into router prompt
5. Test with real conversations
6. Decide on full async conversion based on latency observations

This gives you the "memory of a person" capability without a full architectural overhaul upfront.

---

## References

- [Zep Documentation](https://help.getzep.com/)
- [Zep Whitepaper (arXiv)](https://arxiv.org/abs/2501.13956)
- [Graphiti GitHub](https://github.com/getzep/graphiti)
- [Zep Cloud](https://www.getzep.com/)
