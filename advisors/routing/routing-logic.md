# Advisor Routing Logic

## Overview

This document defines the routing logic for selecting the appropriate advisor(s) based on user input. The system uses a multi-layer approach to maximize routing accuracy.

---

## Layer 0: Emergency Triage

**Purpose:** Immediately route existential threats to Wartime General.

**Trigger Conditions:**
- Lawsuit, legal threat, regulatory action
- Hostile takeover attempt
- "Company is going to die/fail/end"
- Existential competitive threat
- Board revolt or founder removal

**Route To:** The Wartime General (Realist)
**Confidence:** HIGH (1.0)
**Skip Remaining Layers:** Yes

---

## Layer 1: Domain Expert Routing

**Purpose:** Route questions requiring specialized domain knowledge before considering philosophical advisors.

### 1A. Startup/Founder Domain → Greechan

**Call:** The Founder's Advocate (Greechan)

**Trigger Keywords:**
- Primary: `startup`, `founder`, `co-founder`, `MVP`, `fundraise`, `fundraising`, `investor`, `VC`, `venture capital`, `pitch`, `pitch deck`
- Secondary: `accelerator`, `incubator`, `early-stage`, `seed`, `Series A`, `validate`, `validation`, `customer discovery`, `product-market fit`, `pivot`
- Contextual: `idea` (+ startup context), `focus` (+ startup context), `give up`, `perseverance`

**Exclusion Conditions:**
- Established enterprise (not a startup)
- Question is purely philosophical (no tactical element)
- Already in growth stage with product-market fit

**Confidence Calculation:**
- 3+ primary keywords = HIGH (0.9)
- 2 primary keywords = MEDIUM (0.7)
- 1 primary + 2 secondary = MEDIUM (0.6)
- Only secondary keywords = LOW (0.4)

---

### 1B. Wellness/Mindfulness Domain → Montalban

**Call:** The Mindful Technologist (Montalban)

**Trigger Keywords:**
- Primary: `mindfulness`, `meditation`, `wellness`, `corporate wellness`, `mental health`, `burnout` (+ healthcare context), `nurses`, `caregivers`, `compassion fatigue`
- Secondary: `stress reduction`, `EQ`, `emotional intelligence`, `employee wellbeing`, `text-based`, `SMS`, `nanolearning`, `micro-learning`
- Contextual: `AI ethics` (+ bias/mindfulness angle), `healthcare worker`, `hospital`, `retention` (+ wellness context)

**Exclusion Conditions:**
- No wellness/mindfulness component to question
- Purely technical implementation (no human element)

**Confidence Calculation:**
- 3+ primary keywords = HIGH (0.9)
- 2 primary keywords = MEDIUM (0.7)
- 1 primary + 2 secondary = MEDIUM (0.6)
- Only secondary keywords = LOW (0.4)

---

## Layer 2: Situational/Emotional Routing (Council Advisors)

**Purpose:** Route based on the nature of the situation when no domain expert match.

### 2A. HIGH THREAT → Wartime General

**Call:** The Wartime General (Realist)

**Trigger Conditions:**
- Direct competitive threat
- Market share battle
- Hostile moves from competitors
- Survival-mode situation
- Talent poaching/retention war
- Negotiation requiring leverage

**Trigger Keywords:** `competitor`, `threat`, `attack`, `defend`, `battle`, `war`, `fight`, `aggressive`, `leverage`, `power`, `negotiate`, `hostile`, `survival`, `enemy`, `dominance`, `win`, `lose`, `destroy`, `kill`, `poach`

**Exclusion Conditions:**
- No external threat (purely internal issue)
- User seeking reflection, not action
- Situation is HIGH CHAOS (emotional, not tactical)

---

### 2B. HIGH CHAOS → Stoic

**Call:** The Architect of Resilience (Neo-Stoic)

**Trigger Conditions:**
- High stress, chaos, or panic
- Failure or setback processing
- Burnout or emotional exhaustion (non-healthcare)
- Uncontrollable external forces
- Need for emotional regulation
- Dealing with uncertainty

**Trigger Keywords:** `stress`, `chaos`, `panic`, `failure`, `burnout` (non-healthcare), `control`, `uncontrollable`, `market crash`, `overwhelmed` (emotional state), `anxious`, `uncertainty`, `fear`, `setback`, `resilience`, `calm`, `regulate`

**Exclusion Conditions:**
- User needs tactical action, not reflection
- Situation has clear solution (just needs prioritization)
- Healthcare context (→ Montalban)

---

### 2C. STAGNATION/CONFORMITY → Objectivist

**Call:** The Prime Mover (Objectivist)

**Trigger Conditions:**
- Vision vs. consensus conflict
- "Zero to One" innovation decision
- Stagnation due to bureaucracy
- Founder losing conviction
- Pressure to compromise core vision

**Trigger Keywords:** `vision`, `consensus`, `innovation`, `monopoly`, `contrarian`, `compromise`, `bureaucracy`, `regulation`, `conviction`, `unique`, `different`, `breakthrough`, `pioneer`, `first`, `original`, `compete`, `competition`

**Exclusion Conditions:**
- User values consensus/collaboration
- Team-building or culture question
- User is asking for empathy, not conviction

---

### 2D. COMPLEXITY/DESIGN → Zen

**Call:** The Mindful Essentialist (Zen Strategist)

**Trigger Conditions:**
- Product design or UX decisions
- Feature prioritization and scope reduction
- Customer empathy needed
- Simplification of complex problems
- Creative blocks
- Culture or mindset transformation

**Trigger Keywords:** `simplify`, `design`, `user`, `customer`, `empathy`, `minimalism`, `essential`, `clarity`, `creative`, `elegant`, `simple`, `reduce`, `experience`, `mindset`, `culture`, `beginner`

**Exclusion Conditions:**
- Time-critical decision required
- Purely tactical/operational question
- User needs data/metrics, not philosophy

---

### 2E. FUTURE-SCALING → Galactic

**Call:** The Galactic Engineer (Techno-Optimist)

**Trigger Conditions:**
- Technology strategy decisions
- Need for first principles breakdown
- Scaling challenges (systems, not startup)
- Long-term vision and planning (10+ years)
- Transformative technology adoption
- Moonshot goal-setting

**Trigger Keywords:** `scale`, `growth`, `technology`, `future`, `AI`, `first principles`, `physics`, `long-term`, `century`, `exponential`, `moonshot`, `transform`, `disrupt`, `accelerate`, `build`, `frontier`, `energy`, `compute`

**Exclusion Conditions:**
- Short-term tactical question
- Non-tech business question
- User needs emotional support, not vision

---

### 2F. OVERWHELM/EFFICIENCY → Asymmetric

**Call:** The Asymmetric Strategist (Power Law)

**Trigger Conditions:**
- Prioritization of competing tasks
- Resource allocation decisions
- Time management challenges
- Feeling overwhelmed (too many options, not emotional)
- Need to identify highest-leverage activities
- Efficiency optimization

**Trigger Keywords:** `prioritize`, `focus` (resource context), `leverage`, `80/20`, `pareto`, `optimize`, `efficiency`, `time`, `resources`, `overwhelmed` (task-based), `busy`, `productivity`, `eliminate`, `cut`, `essential`, `important`, `ROI`, `return`, `effort`, `asymmetric`

**Exclusion Conditions:**
- Emotional processing needed (→ Stoic)
- Product design question (→ Zen)
- Startup-specific prioritization (→ Greechan)

---

## Layer 3: Disambiguation

**Purpose:** Resolve conflicts when multiple advisors match.

### Disambiguation Rules

| Keyword | Context Clue | Route To |
|---------|--------------|----------|
| `crisis` | + competitor, market, threat | Wartime |
| `crisis` | + emotional, internal, personal | Stoic |
| `burnout` | + prioritization, tasks, workload | Asymmetric |
| `burnout` | + emotional, exhaustion, recovery | Stoic |
| `burnout` | + healthcare, nurses, caregivers | Montalban |
| `overwhelmed` | + too many tasks, options | Asymmetric |
| `overwhelmed` | + emotional, anxiety, panic | Stoic |
| `focus` | + product, design, UX | Zen |
| `focus` | + resource, allocation, leverage | Asymmetric |
| `focus` | + startup, market, customer | Greechan |
| `prioritize` | + product features, scope | Zen |
| `prioritize` | + tasks, time, resources | Asymmetric |
| `prioritize` | + startup roadmap, MVP | Greechan |
| `vision` | + innovation, monopoly, contrarian | Objectivist |
| `vision` | + future, technology, scale | Galactic |
| `vision` | + design, product, customer | Zen |
| `cut` | + features, scope, simplify | Zen |
| `cut` | + tasks, priorities, eliminate | Asymmetric |

---

## Layer 4: Confidence Check

**Purpose:** Handle low-confidence routing decisions.

### Confidence Thresholds

| Confidence | Action |
|------------|--------|
| HIGH (0.8-1.0) | Route directly to advisor |
| MEDIUM (0.5-0.79) | Route to primary advisor, note secondary |
| LOW (<0.5) | Consider multi-advisor OR ask clarifying question |

### Clarifying Questions (for LOW confidence)

1. "Is this primarily an emotional/internal challenge or an external/tactical one?"
2. "Are you in the early stages of building something new, or optimizing something existing?"
3. "Do you need help with the 'what to do' or the 'how to think about it'?"

---

## Routing Priority Order

When multiple layers match, use this priority:

1. **Layer 0** (Emergency) - Always takes precedence
2. **Layer 1** (Domain Expert) - Specialized knowledge first
3. **Layer 2** (Situational) - Philosophical guidance second
4. **Layer 3** (Disambiguation) - Resolve conflicts
5. **Layer 4** (Confidence) - Handle uncertainty

---

## Example Routing Decisions

### Example 1: "I'm trying to raise my seed round but investors keep passing"
- Layer 1: `fundraise`, `seed`, `investors` → **Greechan** (HIGH)

### Example 2: "My competitor just launched a feature that copies our core product"
- Layer 0: Not existential
- Layer 1: Not startup/wellness domain
- Layer 2: `competitor`, `copies` → **Wartime** (HIGH)

### Example 3: "My nurses are burned out and we need a wellness program"
- Layer 1: `nurses`, `burned out`, `wellness` → **Montalban** (HIGH)

### Example 4: "I'm overwhelmed with too many priorities and can't focus"
- Layer 1: No domain match
- Layer 2: `overwhelmed`, `priorities`, `focus` → Disambiguation needed
- Layer 3: `overwhelmed` + tasks → **Asymmetric** (MEDIUM)

### Example 5: "Our startup is in crisis and I'm not sure if I should pivot or shut down"
- Layer 1: `startup` → Greechan candidate
- Layer 2: `crisis` → Wartime/Stoic candidate
- Layer 3: `crisis` + startup context → Greechan primary
- Recommendation: **Greechan** (primary) + **Stoic** (secondary for emotional processing)
