# Multi-Advisor Consultation Patterns

## When to Use Multiple Advisors

Some situations benefit from consulting multiple advisors, either sequentially or in parallel. This document defines the patterns for multi-advisor consultations.

---

## Combination Triggers

Use multi-advisor consultation when:
1. **Confidence is LOW (<0.5)** on primary routing
2. **Situation spans multiple domains** (e.g., startup + wellness)
3. **User explicitly requests multiple perspectives**
4. **Situation has both tactical AND emotional components**

---

## Defined Combination Patterns

### Pattern 1: Startup in Crisis

**Situation:** A founder facing an existential threat to their startup.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Wartime General | Tactical survival actions |
| Secondary | Greechan | Startup-specific pivot/perseverance guidance |

**Example Query:** "A competitor just raised $50M and is copying our product. Should I pivot or fight?"

**Consultation Order:**
1. Wartime General for immediate defensive/offensive moves
2. Greechan for startup-specific strategic options

---

### Pattern 2: Burnout + Prioritization

**Situation:** User is emotionally exhausted AND needs help cutting tasks.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Asymmetric | Ruthless prioritization of tasks |
| Secondary | Stoic | Emotional regulation and resilience |

**Example Query:** "I'm working 80 hours a week, can't prioritize, and feel like I'm going to burn out."

**Consultation Order:**
1. Asymmetric for immediate task triage (80/20, cut the noise)
2. Stoic for sustainable mental framework

---

### Pattern 3: AI Ethics + Wellness

**Situation:** Questions about AI development that involve human wellbeing.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Galactic | Technology strategy and AI implementation |
| Secondary | Montalban | Human wellbeing, bias reduction, mindfulness |

**Example Query:** "How do we ensure our AI doesn't perpetuate bias while still shipping fast?"

**Consultation Order:**
1. Galactic for first-principles tech strategy
2. Montalban for mindfulness-based bias reduction practices for the team

---

### Pattern 4: Product Design + Innovation

**Situation:** Need both customer empathy AND contrarian thinking.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Zen | Customer empathy, simplification, elegance |
| Secondary | Objectivist | Conviction to ignore consensus, build something new |

**Example Query:** "Our customers are asking for features that would make the product bloated, but I feel we should go a different direction."

**Consultation Order:**
1. Zen for understanding the underlying customer need
2. Objectivist for conviction to follow your vision despite requests

---

### Pattern 5: Healthcare Startup Validation

**Situation:** Building a startup in the healthcare/wellness space.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Greechan | Startup tactics, MVP, fundraising |
| Secondary | Montalban | Domain expertise in wellness/healthcare |

**Example Query:** "I'm building an app for nurse burnout. How do I validate the idea and what features should the MVP have?"

**Consultation Order:**
1. Greechan for startup methodology (customer discovery, MVP)
2. Montalban for healthcare-specific insights (compassion fatigue, micro-dosing resilience)

---

### Pattern 6: Scaling + Emotional Crisis

**Situation:** Company is growing rapidly but founder is struggling emotionally.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Galactic | Scaling strategy, systems thinking |
| Secondary | Stoic | Founder mental resilience |

**Example Query:** "We just closed Series B and I'm terrified of scaling. I feel like an imposter."

**Consultation Order:**
1. Galactic for scaling frameworks and first principles
2. Stoic for emotional regulation and imposter syndrome

---

### Pattern 7: Vision Conflict in Established Company

**Situation:** Founder losing conviction amid board/investor pressure.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Objectivist | Defend vision, reject compromise |
| Secondary | Wartime | Navigate power dynamics with board |

**Example Query:** "My board wants me to pivot to enterprise but I believe in our consumer vision."

**Consultation Order:**
1. Objectivist for conviction to defend vision
2. Wartime for tactical board management

---

### Pattern 8: Corporate Wellness + Prioritization

**Situation:** HR leader needs to implement wellness but has limited resources.

| Role | Advisor | Purpose |
|------|---------|---------|
| Primary | Montalban | Wellness implementation expertise |
| Secondary | Asymmetric | Resource prioritization, highest-leverage actions |

**Example Query:** "I have budget for one wellness initiative this year. What should it be?"

**Consultation Order:**
1. Montalban for wellness domain expertise
2. Asymmetric for identifying highest-ROI intervention

---

## Anti-Patterns: When NOT to Combine

| Combination | Why It Fails |
|-------------|--------------|
| Objectivist + Zen | Conflicting philosophies (conviction vs. empathy) |
| Wartime + Stoic | User needs action OR reflection, not both at once |
| Galactic + Greechan | Scale thinking conflicts with early-stage focus |
| Asymmetric + Zen | Ruthlessness conflicts with mindful consideration |

**Exception:** These combinations CAN work when used sequentially for different aspects of the problem, but should not be presented simultaneously.

---

## Consultation Output Format

When using multiple advisors, structure the output as:

```
## [Primary Advisor Name] Says:
[Primary advisor's perspective and recommendations]

---

## [Secondary Advisor Name] Adds:
[Secondary advisor's additional perspective]

---

## Synthesized Recommendation:
[Unified action plan incorporating both perspectives]
```

---

## Confidence Thresholds for Combination

| Primary Confidence | Action |
|-------------------|--------|
| 0.8-1.0 | Use primary only (secondary optional) |
| 0.5-0.79 | Use primary + note secondary perspective |
| 0.3-0.49 | Use combination pattern |
| <0.3 | Ask clarifying question before routing |
