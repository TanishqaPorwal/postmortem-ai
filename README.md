# postmortem-ai

An AI tool that turns messy incident chatter into a trustworthy postmortem in minutes, and mines past incidents to show leadership where reliability investment will pay off most.

> 🚧 Work in progress. See [TASKS.md](TASKS.md) for the build plan.

## What it does

| Part | User | What it does |
|---|---|---|
| **A: Postmortem Drafter** | On-call engineer | Turns an incident Slack thread into a structured postmortem draft that cites its sources. It flags a root cause as unconfirmed instead of guessing. |
| **B: Pattern Miner** | Engineering manager / SRE lead | Extracts structured fields from many postmortems and shows recurring causes and recommendations on a dashboard. |

## Run locally

Requires Python 3.11+.

```bash
git clone https://github.com/TanishqaPorwal/postmortem-ai.git
cd postmortem-ai
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Repo layout

```
data/      public postmortems, synthetic threads, game-day threads, labels
src/       drafter, miner, evals, judge, prompt templates
docs/      PRD, user research, eval report, architecture
app.py     Streamlit app
```

## License

[MIT](LICENSE)
