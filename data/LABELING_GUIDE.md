# Labeling cheat sheet for `labels.csv`

Full rules: [src/prompts/schema.json](../src/prompts/schema.json). Example row: `001-amazon` in `labels.csv`.

| Column | Allowed values / format | Where to look in the postmortem |
|---|---|---|
| `id` | Same as `sources.csv`, e.g. `001-amazon` | Filename |
| `root_cause_category` | `deploy` · `config` · `capacity` · `dependency` · `hardware` · `human_error` · `other` | "Root cause" paragraph |
| `trigger` | One sentence, paraphrased, no added facts | Opening summary |
| `detection_method` | `alert` · `customer` · `engineer` · `unknown` (no evidence in the report; don't guess) | Timeline: "we were alerted / paged / customers reported" |
| `duration_minutes` | Whole number, impact start → full recovery. **Empty** if unknown | Timeline timestamps |
| `customer_impact` | One sentence: what customers saw + how widely | Opening summary |
| `action_items` | `"[""item one"", ""item two""]"` · empty list `"[]"` | "What we're doing" / "Next steps" |
| `labeler_notes` | Free text: guesses, ambiguity | Your own judgment |

## Root cause, quick decision
- A **code/binary release** broke it → `deploy`
- A **config/data change** (flags, DNS, routing, certs) broke it → `config`
- **Too much load** / resources ran out → `capacity`
- **Someone else's service** failed (vendor or upstream team) → `dependency`
- **Physical failure** (disk, power, network gear) → `hardware`
- **A person ran a manual command** outside any pipeline → `human_error`
- More than one applies → choose the **earliest** cause in the chain

## Reports with more than one issue
- **One incident, several linked problems** → one row, labeled with the earliest cause. Put the other causes in `labeler_notes`.
- **Separate, unrelated incidents in one report** → skip it and label a different report. *Why:* there is no single correct answer, so it would make the accuracy score less reliable.
- **If you must keep such a report** → label only the incident with the biggest customer impact, fill every column for that incident, and name the others in `labeler_notes`.

## Duration when an incident has several phases
- Count from the **first** customer impact to the **final** full recovery, including any gaps between phases. Don't add the phases together. *Why:* the schema defines duration as start to full recovery, and the LLM is scored against that.
- If the report gives only per-phase lengths and no timestamps to work out the full span, leave the duration empty and put the phase lengths in `labeler_notes`.

## CSV formatting rules
- Edit in VS Code as plain text, not Excel.
- No commas *inside* the plain-text fields (`trigger`, `customer_impact`, `labeler_notes`); use `;` instead. Commas between columns are fine.
- `action_items` is the exception: it's a JSON list, so its commas between items are required. Don't put commas inside an item, though.
- Leave a missing duration empty: `...,alert,,DNS lookups...`
