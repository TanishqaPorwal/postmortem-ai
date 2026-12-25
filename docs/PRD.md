# PRD: Postmortem AI

| | |
|---|---|
| **Product** | Postmortem AI: an AI postmortem drafter + incident pattern miner |
| **Author** | Tanishqa Porwal |
| **Status** | Draft. User interview evidence pending. |
| **Last updated** | 2026-12-21 |

> **One-line pitch:** Turn messy incident chatter into a trustworthy postmortem in minutes, and mine past incidents to show leadership where reliability investment will pay off most.

---

## 1. Problem

### 1.1 Writing postmortems is slow and happens at the worst time
After an incident is resolved, someone has to rebuild what happened from a long Slack thread, alerts, dashboards and logs. The thread is full of wrong early guesses, side conversations and people talking past each other. By the time the postmortem is due, responders have usually moved on to the next urgent thing, so the write-up is late, thin, or both.

> 📝 **TODO (interviews):** How long the last postmortem took each interviewee, and which part they named as most painful. Add 2–3 direct quotes.

### 1.2 Lessons get lost across postmortems
Companies collect hundreds or thousands of postmortems, but almost nobody reads them together. Each one's action items get tracked, but causes that recur across teams go unnoticed, so the same kinds of incident keep happening.

> 📝 **TODO (interviews):** Has anyone's team ever looked across past postmortems for patterns? What happened?

### 1.3 Why a generic AI summary isn't enough
A plain "summarize this thread" prompt produces confident, polished text, which is dangerous when the facts matter.

**The opportunity:** a drafter whose every claim can be checked against its source and that says "unconfirmed" instead of guessing, plus a miner that turns a pile of postmortems into a ranked view of where reliability investment would help most.

## 2. Users

### Primary: On-call engineer (uses the Drafter)
| | |
|---|---|
| **Who** | Backend or platform engineer on an on-call rotation; was the incident commander or a main responder |
| **Situation** | The incident was resolved yesterday; the postmortem is due before the review meeting |
| **Job to be done** | "Get me from a 300-message Slack thread to a correct first draft I can edit, not rewrite." |
| **Pains** | Rebuilding the timeline by scrolling; working out which guess turned out to be right; finding exact timestamps |
| **Will trust it if** | Every claim links to the message it came from, and it admits uncertainty instead of guessing |

> 📝 **TODO (interviews):** Confirm or replace the pains and trust conditions with what interviewees said.

### Secondary: Engineering manager or SRE lead (uses the Insights dashboard)
| | |
|---|---|
| **Who** | Owns reliability for several teams; plans the quarterly roadmap |
| **Situation** | Needs to justify reliability headcount or a platform investment |
| **Job to be done** | "Show me which kinds of failure keep hurting us, and what fixing them would be worth." |
| **Pains** | Postmortems are inconsistent; nobody has time to read them all; arguments rest on anecdotes |
| **Will trust it if** | Every insight shows the counts it is based on and links back to the incidents |

### User stories
| ID | As a… | I want to… | So that… |
|---|---|---|---|
| US1 | On-call engineer | paste an incident thread and get a structured postmortem draft | I start from 80% done instead of a blank page |
| US2 | On-call engineer | click any sentence in the draft and see the message it came from | I can verify it in seconds instead of re-reading the thread |
| US3 | On-call engineer | be warned when the root cause was never confirmed in the thread | I don't publish an early wrong guess as fact |
| US4 | On-call engineer | export the draft as Markdown | I can paste it into our postmortem template and edit it there |
| US5 | Engineering manager | see the most common root-cause categories across all our incidents | I know where reliability investment would pay off |
| US6 | Engineering manager | filter incidents by team or service and by time period | I can compare areas and see trends |
| US7 | Engineering manager | read a few plain-language recommendations, each backed by numbers | I can take them straight into planning conversations |

---

## 3. Solution

The product has two parts that share one data model: the Drafter turns one incident into a postmortem, and the Miner turns many postmortems into patterns.

### 3.1 Postmortem Drafter
**Flow**
1. The engineer pastes a Slack thread or uploads a Slack JSON export.
2. The product numbers each message (`[M12] 14:03 alice: …`) so every claim can point at its source.
3. The draft appears in a fixed structure: summary, timeline, root cause, customer impact, action items.
4. The engineer reviews it: clicks claims to see their source, resolves any warnings, and edits.
5. The engineer exports the draft and owns it from there.

**Draft structure**
| Section | Contents | Citation required |
|---|---|---|
| Summary | 2–4 sentences: what broke, for whom, for how long | Yes |
| Timeline | Time, event, source messages | Yes, for every entry |
| Root cause | Description + status: `confirmed` or `unconfirmed` | Yes |
| Customer impact | Who was affected and how | Yes |
| Action items | Follow-ups proposed in the thread | Yes |

### 3.2 Incident Pattern Miner
**Flow**
1. Postmortems are loaded as plain text.
2. The product extracts the same fields from each one (see schema below).
3. A dashboard summarizes them: causes by category, how incidents were detected, duration by cause.
4. The product writes three recommendations from the aggregated numbers, each citing the counts it is based on.

**Extraction schema**
| Field | Type |
|---|---|
| `root_cause_category` | `deploy` · `config` · `capacity` · `dependency` · `hardware` · `human_error` · `other` |
| `trigger` | Free text: the event that started the incident |
| `detection_method` | `alert` · `customer` · `engineer` · `unknown` |
| `duration_minutes` | Integer |
| `customer_impact` | Free text |
| `action_items` | List of strings |

---

## 4. Requirements

Priority: **P0** = must have for launch; **P1** = should have; **P2** = nice to have.

### 4.1 Drafter
| ID | Requirement | Priority |
|---|---|---|
| D1 | Accept pasted thread text and Slack JSON exports | P0 |
| D2 | Produce a draft with summary, timeline, root cause, impact and action items | P0 |
| D3 | Every claim cites at least one source message ID; claims with no valid citation are removed or flagged | P0 |
| D4 | Root cause is marked `unconfirmed` when the thread never confirms it, with a visible warning | P0 |
| D5 | The output is always labeled a draft; the product never publishes anywhere on its own | P0 |
| D6 | Clicking a claim highlights the cited message(s) | P1 |
| D7 | Export the draft as Markdown | P1 |
| D8 | Built-in sample incidents for trying the product without your own data | P1 |
| D9 | Clear loading state and a friendly error when generation fails | P1 |
| D10 | Show how many claims were dropped for lacking a citation | P2 |

### 4.2 Miner and dashboard
| ID | Requirement | Priority |
|---|---|---|
| M1 | Extract the schema fields from each postmortem | P0 |
| M2 | Charts: incidents by root-cause category, by detection method, duration by category | P0 |
| M3 | Filters by organization or team and by year | P1 |
| M4 | Three recommendations generated from the aggregate numbers, each citing the counts it uses | P1 |
| M5 | Click through from a chart to the incidents behind it | P2 |

### 4.3 Non-functional
| ID | Requirement |
|---|---|
| N1 | A draft for a typical thread (≤ 300 messages) is ready in under 60 seconds |
| N2 | Incident text is not stored after the session ends |
| N3 | API keys are never exposed to the browser or committed to source control |
| N4 | Usage is capped per user so a public deployment can't run up unbounded cost |

### 4.4 Edge cases
| Case | Expected behavior |
|---|---|
| Thread never identifies the cause | Root cause `unconfirmed`, with the leading hypotheses and their citations |
| Early guess later proven wrong | Timeline shows the guess and when it was ruled out; root cause uses the later, confirmed message |
| Thread is mostly noise or isn't an incident | Short draft that says so; no invented content |
| Thread is longer than the model can read at once | Tell the user it was too long; never silently truncate |
| Postmortem missing a field (e.g. no duration) | Field left empty, not guessed |

---

## 5. Product decisions

| Decision | Why |
|---|---|
| Flag "unconfirmed" instead of guessing a root cause | Incident threads are full of wrong early guesses. A confident wrong root cause is worse than an honest gap. |
| Every claim cites a source message | Makes the draft checkable in seconds, and makes hallucinations measurable. |
| Never publish automatically | Keeps a human accountable and keeps the learning that comes from writing the postmortem. |
| Structured output, not free text | Can be validated, rendered with citations and scored automatically. |
| Recommendations must cite their numbers | A manager can defend them in a planning meeting, and spot a weak one quickly. |

---

## 6. Success metrics

### North star
**Time from incident resolved to postmortem ready for review**, with quality held steady.

### Product metrics
| Metric | Target |
|---|---|
| Drafting time vs. writing from scratch | ≥ 50% less |
| Share of drafts the engineer edits and keeps (vs. discards and rewrites) | ≥ 70% |
| Users who would use it for their next incident | ≥ 3 of 5 tested |

> 📝 **TODO (interviews):** Record today's baseline drafting time (median of what interviewees report). The 50% target is measured against it.

### Quality guardrails
These must hold before any launch; a release that breaks one doesn't ship.

| Metric | Definition | Target |
|---|---|---|
| Hallucination rate | % of claims with a missing or invalid citation, or contradicted by the thread | < 5% |
| Fact recall | % of the key facts of an incident present in the draft | ≥ 80% |
| Root-cause accuracy | % of drafts naming the true cause, not an early wrong guess | ≥ 80% |
| Unconfirmed-flag accuracy | % of drafts flagging "unconfirmed" exactly when the thread never confirms a cause | ≥ 90% |
| Field extraction accuracy | Agreement with human labels on the miner's categorical fields | ≥ 85% |
| Cost per draft | Model cost for one draft | Tracked; used to choose the model |

---

## 7. Scope

### In scope (v1)
- Drafter for pasted or exported Slack threads
- Miner and dashboard over a collection of postmortems
- Markdown export
- A web app anyone can try with sample incidents

### Out of scope (v1)
| Not in v1 | Why |
|---|---|
| Live Slack bot | Needs workspace installs and permissions; adds nothing to whether the drafts are good |
| Auto-publishing | Writing the postmortem is part of how teams learn, and unreviewed AI postmortems invite over-trust |
| PagerDuty, Opsgenie or Jira integrations | Integration plumbing; v1 tests whether the core drafting and mining are valuable |
| Accounts, teams and saved history | Not needed to prove value; adds data-storage risk |
| Automatic redaction of secrets and personal data | Planned for v2; until then the product is for public or non-sensitive incidents only |

---

## 8. Risks and mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| **Hallucinated root cause** | Team fixes the wrong thing; trust in the product collapses | Required citations; claims without a valid source removed; `unconfirmed` status; root-cause accuracy tracked as its own guardrail |
| **Over-trust in AI drafts** | Engineers rubber-stamp a draft and skip the reflection that produces learning | Always labeled a draft; no auto-publish; warnings stay visible until resolved; click-to-verify citations |
| **Sensitive data in threads** | Customer data, secrets or internal hostnames sent to an LLM provider | Incident text not stored; usage guidance for v1; redaction before the model call planned for v2 (Canva already strips links, emails and channel names before calling an LLM) |
| **Categories too coarse** | Dashboard insights are vague ("config is bad") | Keep `trigger` as free text alongside the category; recommendations must cite specific counts; revisit categories after user feedback |
| **Model cost** | Public demo runs up an unexpected bill | Per-user usage cap; cost per draft tracked; cheaper model used if quality holds |

---

## 9. Roadmap

| Release | What's in it |
|---|---|
| **v1** | Drafter with citations and unconfirmed flag; miner dashboard; Markdown export; sample incidents |
| **v2** | Slack bot that drafts a postmortem when an incident channel is archived; redaction of secrets and personal data; PagerDuty, Opsgenie and Jira integrations |
| **Later** | Learn from the edits engineers make to drafts; "this looks like incident #23" similar-incident search |

---

## 10. Open questions

- What drafting time do engineers report today? (Sets the baseline for the main target.)
- Beyond citations, what would make an engineer trust an AI draft?
- Is a 7-value root-cause category list detailed enough for useful insights, or does it need sub-categories?
- Which model gives the best quality per dollar for drafting?
