# 🛠️ Project Tasks: AI Postmortem Drafter + Incident Pattern Miner

> **One-line pitch:** An AI tool that turns messy incident chatter into a trustworthy postmortem in minutes, and mines past incidents to show leadership where reliability investment will pay off most.

This file tracks every task needed to build, evaluate, and showcase the project in **7 days** (~6–8 hrs/day).
Tick each box (`- [x]`) as you go. GitHub renders these as checkboxes.

---

## 📌 Project Overview

### The Problem
1. **Writing postmortems is slow.** After an incident, engineers spend hours digging through Slack threads, alerts, and logs to rebuild the timeline and root cause.
2. **Lessons get lost.** Companies collect hundreds of postmortems, but nobody analyzes them together to spot recurring patterns.

### The Solution
| Part | User | What it does |
|---|---|---|
| **A: Postmortem Drafter** | On-call engineer | Turns an incident Slack thread into a structured, cited postmortem draft. It flags an unconfirmed root cause instead of guessing. |
| **B: Pattern Miner** | Engineering manager / SRE lead | Extracts structured fields from many postmortems and shows recurring causes and recommendations on a dashboard. |

### Industry Evidence
- Datadog: [LLMs for postmortems](https://datadoghq.com/blog/engineering/llms-for-postmortems)
- Zalando: [AI-powered postmortem analysis](https://engineering.zalando.com/posts/2025/09/dead-ends-or-data-goldmines-ai-powered-postmortem-analysis.html)
- Canva: [Summarising post-incident reviews with GPT-4](https://canva.dev/blog/engineering/summarise-post-incident-reviews-with-gpt4)

### Scope for v1
- ✅ Paste or upload a Slack thread (text or JSON export)
- ✅ 20 incidents in the drafter test set, 50 public postmortems for the miner
- ❌ No live Slack bot, no PagerDuty integration, no auto-publishing (planned for v2)

---

## 🧰 Tech Stack

| Need | Tool |
|---|---|
| Language | Python 3.11+ |
| LLM | Claude API (or any LLM API) with structured JSON output |
| UI + dashboard | Streamlit + Plotly |
| Data | pandas, JSON/CSV files (no database) |
| Deployment | Streamlit Community Cloud |
| Incident simulation | [OpenTelemetry Demo](https://github.com/open-telemetry/opentelemetry-demo) + Docker + a free Slack workspace |
| Demo video | Loom |

---

## 📁 Repo Structure

```
postmortem-ai/
├── data/
│   ├── postmortems/          # 50 public postmortems (.txt), with source links
│   ├── synthetic_threads/    # 15 generated Slack threads + key facts
│   ├── gamedays/             # real game-day threads + hand-written answer keys
│   └── labels.csv            # hand-labeled extraction answer key
├── src/
│   ├── drafter.py            # Part A
│   ├── miner.py              # Part B
│   ├── evals.py              # eval harness + metrics
│   ├── judge.py              # LLM-as-judge
│   └── prompts/              # prompt templates (versioned)
├── docs/
│   ├── PRD.md
│   ├── user_research.md
│   ├── eval_report.md
│   └── architecture.png
├── app.py                    # Streamlit app
├── requirements.txt
├── .env.example
├── .gitignore
├── TASKS.md                  # this file
└── README.md
```

---

## ⚙️ Day 0: Setup (≈1 hr, do before Day 1)

- [x] Create GitHub repo `postmortem-ai` (public) with a README, a `.gitignore` (Python) and an MIT license
- [x] Create the folder structure above
- [x] Set up a Python virtual environment and `requirements.txt` (`anthropic`, `streamlit`, `pandas`, `plotly`, `python-dotenv`)
- [x] Get an LLM API key and store it in `.env`
- [x] Add `.env` to `.gitignore` and create `.env.example` with placeholder values
- [x] Install Docker (needed for the OpenTelemetry Demo)
- [x] Create a free Slack workspace for game days

---

## 📅 Day 1: Research & PRD

### User research
- [ ] Message 5–8 engineers with on-call experience (friends, classmates, LinkedIn, r/sre)
- [ ] Hold at least 3 short 15-minute interviews
  - [ ] "Walk me through the last postmortem you wrote."
  - [ ] "What part is most painful?"
  - [ ] "Would you trust an AI draft? What would make you trust it?"
- [ ] Write interview notes and key quotes in `docs/user_research.md`

### PRD (`docs/PRD.md`)
- [ ] Problem statement, with evidence links and interview quotes (evidence links done; add quotes after interviews)
- [x] User personas: on-call engineer (Part A), engineering manager or SRE lead (Part B)
- [x] Goals:
  - [x] Drafting time reduced by 50% or more
  - [x] Hallucination rate under 5%
- [x] Non-goals: live Slack bot, auto-publishing, PagerDuty integration
- [x] Success metrics:
  - [x] Fact recall
  - [x] Hallucination rate
  - [x] Root-cause accuracy
  - [x] Field extraction accuracy
- [x] Risks:
  - [x] Hallucinated root causes
  - [x] Over-trust in AI drafts
  - [x] Privacy of incident data

### Data collection
- [x] Collect 50 public postmortems into `data/postmortems/` as `.txt` files
  - [x] [danluu/post-mortems](https://github.com/danluu/post-mortems)
  - [x] Cloudflare blog incident write-ups
  - [x] AWS Post-Event Summaries
  - [x] GitHub availability reports
  - [x] Google Cloud status incident reports
- [x] Record the source URL for each postmortem in `data/postmortems/sources.csv`
- [ ] Schedule game day #1 (Day 3) and game day #2 (Day 4) with 2–3 friends

**✅ Day 1 Deliverables:** PRD, interview notes, 50 postmortems saved

---

## 📅 Day 2: Labels & Test Data

### Extraction schema
- [x] Define the schema in `src/prompts/schema.json`:
  ```
  root_cause_category: deploy | config | capacity | dependency | hardware | human_error | other
  trigger: string
  detection_method: alert | customer | engineer | unknown
  duration_minutes: int
  customer_impact: string
  action_items: list[string]
  ```
- [x] Hand-label 30 of the 50 postmortems and save them to `data/labels.csv`

### Synthetic incident threads
- [ ] Pick 15 labeled postmortems to use as answer keys
- [ ] For each one, list 5–8 key facts the draft must contain and save them as `key_facts.json`
- [ ] Generate a messy Slack thread for each one with a different LLM than the drafter, including:
  - [ ] Wrong early guesses
  - [ ] Side chatter and people talking past each other
  - [ ] Timestamps and log snippets
- [ ] Hand-edit 5 threads so they feel realistic
- [ ] Save the threads to `data/synthetic_threads/`

### Simulation setup
- [ ] Clone and run the OpenTelemetry Demo locally with Docker
- [ ] Test at least 2 failure flags, such as payment service failure or memory leak
- [ ] Create an `#incident` channel in the Slack workspace

**✅ Day 2 Deliverables:** 30 labeled postmortems, 15 synthetic threads with key facts, demo app running

---

## 📅 Day 3: Build Part A, the Drafter

### Core pipeline (`src/drafter.py`)
- [ ] Parse input: pasted text or a Slack JSON export
- [ ] Pre-process by numbering each message, e.g. `[M12] 14:03 alice: ...`
- [ ] Prompt the LLM to return structured JSON:
  - [ ] `summary`
  - [ ] `timeline[]` (time, event, `source_ids`)
  - [ ] `root_cause` (text, `status: confirmed | unconfirmed`, `source_ids`)
  - [ ] `impact`
  - [ ] `action_items[]`
- [ ] Require message-ID citations for every claim
- [ ] Set root-cause status to `"unconfirmed"` when the thread doesn't confirm it
- [ ] Validate the JSON output and retry when parsing fails
- [ ] Save the prompt as `src/prompts/drafter_v1.txt`

### First test
- [ ] Run the drafter on 5 synthetic threads
- [ ] Read the outputs by hand and log failure patterns in `docs/eval_report.md`

### 🔥 Game day #1
- [ ] Break the demo app with a failure flag
- [ ] Have 2–3 friends debug it in Slack for 20–30 minutes (don't tell them the cause)
- [ ] Export the Slack thread to `data/gamedays/gameday1/`
- [ ] Write the true postmortem and key facts as the answer key

**✅ Day 3 Deliverables:** working drafter v1, failure notes, 1 real incident

---

## 📅 Day 4: Build Part B, the Miner + Dashboard

### Extraction pipeline (`src/miner.py`)
- [ ] Run all 50 postmortems through the extractor using the schema
- [ ] Save the results to `data/extracted.csv`
- [ ] Compare against the 30 hand labels and calculate accuracy for each field

### Dashboard (Streamlit)
- [ ] Bar chart: root causes by category
- [ ] Pie chart: detection method
- [ ] Box plot: duration by root cause
- [ ] Filters: company and year
- [ ] "Key insights" panel: the LLM writes 3 recommendations from the aggregated stats
- [ ] Make sure the insights cite the numbers they're based on

### 🔥 Game day #2
- [ ] Inject a different failure type, such as a memory leak or slow dependency
- [ ] Export the thread and write the answer key in `data/gamedays/gameday2/`

**✅ Day 4 Deliverables:** extraction CSV, working dashboard, 2 real incidents total

---

## 📅 Day 5: Evals & Iteration ⭐ (most important day)

### Eval harness (`src/evals.py`)
- [ ] Combine the 15 synthetic and 2 game-day incidents into one test set
- [ ] Implement metrics:
  - [ ] **Fact recall:** % of key facts present in the draft
  - [ ] **Hallucination rate:** % of claims with an invalid or missing citation, or contradicted by the thread
  - [ ] **Root-cause accuracy:** found the true cause, not an early wrong guess
  - [ ] **Unconfirmed-flag accuracy:** flags correctly when the cause isn't confirmed
  - [ ] **Latency and cost per draft**

### LLM-as-judge (`src/judge.py`)
- [ ] Hand-score 10 drafts
- [ ] Run the judge on the same 10 and calculate agreement
- [ ] Use the judge only if agreement is 85% or higher; otherwise refine the rubric

### Iterate
- [ ] Record the **v1 baseline** scores
- [ ] Try improvements one at a time, re-running the eval after each:
  - [ ] v2: two steps (extract the timeline first, then draft)
  - [ ] v3: citation check that drops any claim without a valid source
  - [ ] v4: few-shot examples of good postmortems
- [ ] Record before and after scores for each version in the eval table

### Model tradeoff
- [ ] Run the best prompt on a cheaper model and a stronger model
- [ ] Compare quality, cost and latency, and write a short recommendation

### Eval report (`docs/eval_report.md`)
- [ ] Test set description, including which data is synthetic and which is real
- [ ] Metrics table, v1 through final
- [ ] Judge agreement
- [ ] Model comparison
- [ ] Known limitations

**✅ Day 5 Deliverables:** eval table, model comparison, one-page eval report

---

## 📅 Day 6: Polish, Deploy & User Test

### Product polish (`app.py`)
- [ ] Two tabs: **Draft a Postmortem** and **Incident Insights**
- [ ] Clicking a claim highlights the Slack message it cites
- [ ] Show a visible ⚠️ warning on unconfirmed root causes
- [ ] "Try a sample incident" button with preloaded threads
- [ ] Export the draft as Markdown
- [ ] Show loading states and a friendly message when something fails

### Deploy
- [ ] Push to GitHub and check that no secrets are committed
- [ ] Deploy to Streamlit Community Cloud with the API key stored in Streamlit secrets
- [ ] Add a rate limit or usage cap to control API cost
- [ ] Test the live URL on desktop and mobile

### User testing
- [ ] Send a blind A/B comparison (AI draft vs. human-written) to 3–5 engineers
  - [ ] Which is better, and why?
  - [ ] What's wrong or missing?
  - [ ] Would you edit this or rewrite it?
- [ ] Time trial: have one engineer edit an AI draft and write one from scratch
- [ ] Log feedback and quotes in `docs/user_research.md`

**✅ Day 6 Deliverables:** live app URL, user feedback, time-saved data point

---

## 📅 Day 7: Portfolio & Showcase

### README.md
- [ ] Problem statement and one-line pitch
- [ ] Live demo link and demo GIF
- [ ] Architecture diagram (`docs/architecture.png`)
- [ ] Results table with key eval numbers
- [ ] "How I tested without company data" section
- [ ] How to run locally
- [ ] Next steps and roadmap

### Case study (Notion, Medium or personal site)
- [ ] 1. Problem, with industry evidence and interview quotes
- [ ] 2. Users and PRD summary
- [ ] 3. Solution, with screenshots and architecture
- [ ] 4. **How I tested without company data** (standout section)
- [ ] 5. Results: eval table v1 to final, plus model tradeoffs
- [ ] 6. Key product decisions:
  - [ ] Why it flags "unconfirmed" instead of guessing
  - [ ] Why every claim cites a source
  - [ ] Why it never publishes automatically
- [ ] 7. Insights from mining 50 postmortems
- [ ] 8. What I'd do next:
  - [ ] Live Slack bot
  - [ ] PagerDuty integration
  - [ ] Learning from the edits engineers make to drafts

### Demo & resume
- [ ] Record a 2–3 minute Loom demo: problem → live draft → citation click → dashboard insight → eval results
- [ ] Write resume bullets with real numbers:
  - [ ] Eval set size, including game days
  - [ ] Fact recall improvement (X% → Y%) and hallucination rate
  - [ ] LLM-as-judge agreement
  - [ ] Top finding from the miner and the recommendation
- [ ] Add the project to the resume and portfolio site

### Publish
- [ ] LinkedIn post: problem, demo GIF, one surprising insight, links
- [ ] Pin the repo on the GitHub profile
- [ ] Share in relevant communities (r/sre, AI PM communities)

**✅ Day 7 Deliverables:** README, case study, demo video, resume bullets, LinkedIn post 🎉

---

## ✂️ If You Fall Behind, Cut in This Order
1. Game day #2 (one real incident is enough)
2. Model comparison
3. Dashboard polish (simple charts are fine)
4. ❌ **Never cut:** Day 5 evals and the Day 7 case study

---

## 📏 Rules
- **Never** use data from a past or current employer, even anonymized
- Link to original public postmortems instead of republishing them in full
- Clearly label which test data is synthetic, both in the repo and the case study
- Never commit API keys; use `.env` locally and Streamlit secrets in deployment

---

## 🚀 v2 Backlog (after the week)
- [ ] Live Slack bot that drafts a postmortem when an incident channel is archived
- [ ] Integrations with PagerDuty, Opsgenie or Jira
- [ ] Learn from engineer edits, using the changes they make as feedback
- [ ] Grow the test set to 50+ incidents and run more game days
- [ ] Similar-incident search: "this looks like incident #23"
- [ ] Permissions and redaction of PII and secrets in threads
