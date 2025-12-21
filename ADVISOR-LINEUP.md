# Daily Advisor Panel - Advisor Lineup

**Date:** 2024-12-20
**Status:** APPROVED

---

## Final Lineup (8 Advisors)

| # | Name | Scope | Merged From |
|---|------|-------|-------------|
| 1 | **The Philosopher** | Emotional regulation, resilience, burnout, mindfulness | Stoic + Montalban |
| 2 | **The Diplomat** | Empathy, relationships, communication, simplicity | Zen (expanded) |
| 3 | **The Visionary** | Vision defense, contrarian thinking, conviction | Objectivist |
| 4 | **The Strategist** | Long-term thinking, scale, first principles, tech | Galactic |
| 5 | **The General** | Competition, negotiation, power dynamics | Wartime |
| 6 | **The Optimizer** | Daily prioritization, leverage, time management | Asymmetric + Productivity |
| 7 | **The Founder** | Startup tactics, fundraising, validation, early-stage | Greechan (expanded) |
| 8 | **The Chief of Staff** | Daily operations, calendar, email triage | NEW |

---

## Detailed Descriptions

### 1. The Philosopher
**Merged from:** Stoic (Architect of Resilience) + Montalban (Mindful Technologist)

**Scope:**
- Stoic philosophy (Marcus Aurelius, Seneca, Epictetus)
- Modern application (Ryan Holiday)
- Burnout/wellness (Montalban's mindfulness work)
- Emotional regulation for high-performers
- Dichotomy of control
- User's personal Stoic documents

**When to route:**
- High stress, chaos, or panic
- Burnout or emotional exhaustion
- Failure or setback processing
- Need for emotional regulation
- Dealing with uncertainty

**RAG sources to add:**
- Ryan Holiday content
- User's personal Stoic documents
- Mark Montalban's wellness/mindfulness content

---

### 2. The Diplomat
**Evolved from:** Zen (Mindful Essentialist) - EXPANDED

**Scope:**
- Empathy and customer understanding
- Relationship management
- Difficult conversations and conflict resolution
- Communication (emails, meetings)
- Simplicity and minimalism
- Work-life balance
- Saying no gracefully

**When to route:**
- Tense meetings or conversations
- Passive-aggressive emails needing response
- Conflict with co-founders, partners, team
- Need to simplify complex situations
- Relationship-based challenges

**RAG sources:**
- Current Zen sources (Steve Jobs, Satya Nadella)
- Add: Nonviolent Communication, Crucial Conversations

---

### 3. The Visionary
**Evolved from:** Objectivist (Prime Mover)

**Scope:**
- Defending founder vision against compromise
- Contrarian "Zero to One" thinking
- Monopoly creation strategy
- Conviction in the face of doubt
- Rejecting mediocrity

**When to route:**
- Pressure to compromise core vision
- Board/investor conflict on direction
- Need for contrarian perspective
- Founder losing conviction

**RAG sources:**
- Current Objectivist sources (Ayn Rand, Peter Thiel)

---

### 4. The Strategist
**Evolved from:** Galactic (Engineer)

**Scope:**
- Long-term thinking (10-100 year perspective)
- First principles reasoning
- Technology strategy
- Scaling systems and organizations
- Moonshot goal-setting
- Transformative technology adoption

**When to route:**
- Technology strategy decisions
- Need for first principles breakdown
- Scaling challenges
- Long-term vision and planning
- "What big bet should I make?"

**RAG sources:**
- Current Galactic sources (Marc Andreessen, Sam Altman)
- Add: More e/acc content, David Deutsch

---

### 5. The General
**Evolved from:** Wartime General

**Scope:**
- Competitive warfare and market battles
- Crisis management and survival
- Negotiation and leverage tactics
- Power dynamics analysis
- Hostile competitor responses
- Defensive and offensive positioning

**When to route:**
- Direct competitive threats
- Market share battles
- Survival-mode situations
- Negotiation leverage questions
- Need for aggressive action

**RAG sources to add:**
- Sun Tzu - The Art of War
- Robert Greene - 48 Laws of Power, 33 Strategies of War
- Carl von Clausewitz - On War (selected principles)

---

### 6. The Optimizer
**Evolved from:** Asymmetric (Strategist) + Productivity Experts

**Scope:**
- Daily prioritization and focus
- Power law / Pareto principle
- Time management and elimination
- Leverage optimization
- Productivity systems
- Resource allocation

**When to route:**
- Prioritization of competing tasks
- Feeling overwhelmed or scattered
- Time management challenges
- Need to identify highest-leverage activities
- "What should I focus on today?"

**RAG sources to add:**
- Cal Newport - Deep Work, time blocking
- David Allen - GTD
- James Clear - Atomic Habits
- Tim Ferriss - 4-Hour Workweek
- Tiago Forte - Building a Second Brain
- Current: Naval Ravikant, Nassim Taleb, Greg McKeown

---

### 7. The Founder (NEW)
**Evolved from:** Greechan (Founder's Advocate) - EXPANDED

**Scope:**
- Startup tactics and methodology
- Fundraising strategy (when to raise, how much, from whom)
- MVP validation and customer discovery
- Early-stage playbook
- Co-founder dynamics
- Pivot vs. persevere decisions
- Product-market fit

**When to route:**
- "Should I raise or bootstrap?"
- "How do I validate this idea?"
- "What should my MVP include?"
- "How do I find a co-founder?"
- "Should I pivot?"
- Early-stage startup decisions

**RAG sources:**
- Current Greechan content (Founder Institute)
- Add: Paul Graham essays
- Add: Y Combinator Startup School
- Add: First Round Review
- Add: a16z content

---

### 8. The Chief of Staff (NEW)
**New advisor**

**Scope:**
- Daily operations and planning
- Calendar optimization
- Email triage and prioritization
- Meeting prep summaries
- Action item tracking
- Schedule conflict resolution

**When to route:**
- "What do I need to do today?"
- "Summarize my emails"
- "Prep me for my next meeting"
- Calendar conflicts
- Daily/weekly planning

**This is the operational layer** - works WITH other advisors. Others give wisdom, Chief of Staff gives action items.

---

## Removed Advisors

| Old Name | Disposition |
|----------|-------------|
| Stoic (Architect of Resilience) | Merged into The Philosopher |
| Montalban (Mindful Technologist) | Merged into The Philosopher |
| Greechan (Founder's Advocate) | Evolved into The Founder |

---

## Implementation Notes

### Routing Logic Updates Needed
- Update chief-of-staff.md routing to use new names
- Update routing-logic.md with new advisor mappings
- Create new prompt files for each advisor

### Landing Page Updates Needed
- Update Advisors.tsx component with new 7 advisors
- Update DEMO-VIDEO-SCRIPT.md with new advisor names
- Update DemoPlayer.tsx scenarios

### RAG Content Updates Needed
- Add Ryan Holiday content to The Philosopher
- Add user's personal Stoic documents
- Add Art of War to The General
- Add productivity experts to The Optimizer
- Create Chief of Staff initial content
