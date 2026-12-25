"""Collect public postmortems for the Pattern Miner (Part B).

Reads the curated index at github.com/danluu/post-mortems, picks a diverse
set of incidents (capped per company), downloads each page, extracts the
article text, and saves it to data/postmortems/<id>.txt. Every source is
recorded in data/postmortems/sources.csv.

The .txt files are gitignored: we link to the original write-ups instead of
republishing them. Anyone can rebuild the same dataset by running:

    python -m src.collect_postmortems
"""
from __future__ import annotations

import csv
import re
import sys
import time
from collections import OrderedDict, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import requests
import trafilatura

INDEX_URL = "https://raw.githubusercontent.com/danluu/post-mortems/master/README.md"
OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "postmortems"
SOURCES_CSV = OUT_DIR / "sources.csv"

TARGET = 50
MIN_CHARS = 2000  # shorter pages are usually dead links, login walls or stubs
PER_COMPANY_CAP = {"Cloudflare": 6, "Amazon": 5, "GitHub": 5, "Google": 5}
DEFAULT_CAP = 2
# Sections of the index that list incidents (others are meta-lists and credits).
INCIDENT_SECTIONS = {
    "Config Errors",
    "Hardware/Power Failures",
    "Conflicts",
    "Time",
    "Database",
    "Uncategorized",
}
# Out of scope for a software-incident tool: physical systems (power grids,
# spacecraft, water, medical devices), press articles or forum threads that
# retell someone else's incident, and pages that are status hubs rather than
# a postmortem.
EXCLUDE = {
    "ARPANET", "AT&T", "CrowdStrike", "European Space Agency",
    "FirstEnergy / General Electric", "Foursquare", "GPS/GLONASS",
    "Healthcare.gov", "Indian Electricity Grid", "Intel", "Kings College London",
    "Knight Capital", "Linux", "NASA", "North American Electric Power System",
    "OWASA", "Sun", "Sweden", "TUI", "Telstra", "Therac-25",
    "WebKit code repository",
}
HEADERS = {"User-Agent": "Mozilla/5.0 (postmortem-ai research script)"}
ENTRY_RE = re.compile(r"^\[([^\]]+)\]\((https?://[^)\s]+)\)\.?\s*(.*)")


def parse_index(markdown: str) -> list[dict]:
    """Return one dict per incident entry: company, url, section, summary."""
    entries, section = [], None
    for line in markdown.splitlines():
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        if section not in INCIDENT_SECTIONS:
            continue
        m = ENTRY_RE.match(line.strip())
        if m:
            company, url, summary = m.groups()
            entries.append(
                {"company": company.strip(), "url": url, "section": section, "summary": summary.strip()}
            )
    return entries


def order_candidates(entries: list[dict]) -> list[dict]:
    """Priority companies first, then everyone else; companies alternate within each group."""
    entries = [e for e in entries if e["company"] not in EXCLUDE]
    priority = [e for e in entries if e["company"] in PER_COMPANY_CAP]
    others = [e for e in entries if e["company"] not in PER_COMPANY_CAP]
    return round_robin(priority) + round_robin(others)


def round_robin(entries: list[dict]) -> list[dict]:
    """Order candidates so that companies alternate, which keeps the sample diverse."""
    by_company: "OrderedDict[str, list[dict]]" = OrderedDict()
    for e in entries:
        by_company.setdefault(e["company"], []).append(e)
    ordered, depth = [], 0
    while any(len(v) > depth for v in by_company.values()):
        for items in by_company.values():
            if depth < len(items):
                ordered.append(items[depth])
        depth += 1
    return ordered


def guess_year(url: str, text: str) -> str:
    """Best-effort incident year: from the URL first, then the first year in the text."""
    for source in (url, text[:3000]):
        m = re.search(r"(?<!\d)(19[89]\d|20[0-2]\d)(?!\d)", source)
        if m:
            return m.group(1)
    return ""


def slugify(company: str, n: int) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", company.lower()).strip("-") or "unknown"
    return f"{n:03d}-{base}"


def fetch_text(url: str) -> str | None:
    try:
        resp = requests.get(url, headers=HEADERS, timeout=25)
        resp.raise_for_status()
    except requests.RequestException as exc:
        print(f"    skip (fetch failed: {exc.__class__.__name__})")
        return None
    text = trafilatura.extract(resp.text, include_comments=False, include_tables=True, url=url)
    if not text or len(text) < MIN_CHARS:
        print(f"    skip (only {len(text or '')} chars of article text)")
        return None
    return text


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(f"Reading index: {INDEX_URL}")
    index = requests.get(INDEX_URL, headers=HEADERS, timeout=30)
    index.raise_for_status()
    candidates = order_candidates(parse_index(index.text))
    print(f"{len(candidates)} candidate incidents in the index\n")

    for old in OUT_DIR.glob("[0-9][0-9][0-9]-*.txt"):
        old.unlink()  # start clean so files from earlier runs don't linger

    taken: dict[str, int] = defaultdict(int)
    rows: list[dict] = []
    fetched_at = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for c in candidates:
        if len(rows) >= TARGET:
            break
        cap = PER_COMPANY_CAP.get(c["company"], DEFAULT_CAP)
        if taken[c["company"]] >= cap:
            continue
        print(f"[{len(rows) + 1:02d}] {c['company']}: {c['url']}")
        text = fetch_text(c["url"])
        time.sleep(0.5)  # be polite to the sites we read
        if text is None:
            continue
        pid = slugify(c["company"], len(rows) + 1)
        header = f"Source: {c['url']}\nCompany: {c['company']}\n\n"
        (OUT_DIR / f"{pid}.txt").write_text(header + text, encoding="utf-8")
        taken[c["company"]] += 1
        rows.append(
            {
                "id": pid,
                "company": c["company"],
                "year": guess_year(c["url"], text),
                "url": c["url"],
                "danluu_category": c["section"],
                "danluu_summary": c["summary"],
                "chars": len(text),
                "fetched_at": fetched_at,
            }
        )

    with SOURCES_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nSaved {len(rows)} postmortems from {len({r['company'] for r in rows})} companies to {OUT_DIR}")
    return 0 if len(rows) >= TARGET else 1


if __name__ == "__main__":
    sys.exit(main())
