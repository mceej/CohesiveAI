#!/usr/bin/env python3
"""SessionStart hook: inject the ACCESS.md digest into every session.

Prints the hook JSON envelope on stdout. Reads only — no network, no writes —
so it adds no latency worth noticing at session start. If ACCESS.md is older
than STALE_DAYS it says so, loudly, rather than presenting stale facts as current.
"""
import json
import os
import re
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ACCESS = os.path.join(ROOT, "ACCESS.md")
STALE_DAYS = 7


def main():
    try:
        txt = open(ACCESS).read()
    except FileNotFoundError:
        out("⚠️ ACCESS.md is missing. Run `python3 scripts/check_access.py` to rebuild the access registry.")
        return

    m = re.search(r"(?s)<!-- STATUS:BEGIN -->\n(.*?)\n<!-- STATUS:END -->", txt)
    status = (m.group(1).strip() if m else "").strip()
    if not status or status.startswith("_("):
        out("⚠️ ACCESS.md has no verified status yet. Run `python3 scripts/check_access.py`.")
        return

    age_note = ""
    d = re.search(r"Last verified (\d{4}-\d{2}-\d{2})", status)
    if d:
        days = (datetime.now().date() - datetime.strptime(d.group(1), "%Y-%m-%d").date()).days
        if days >= STALE_DAYS:
            age_note = (f"\n\n⚠️ **This was last verified {days} days ago.** Re-run "
                        "`python3 scripts/check_access.py` before relying on it — keys rotate.")

    body = f"""## Access registry (from ACCESS.md — always current at session start)

{status}{age_note}

**Hard rules** (full detail in `ACCESS.md`, project context in `CLAUDE.md`):
1. No client-facing email without John's explicit go-ahead — draft, then ask.
2. No `POST /schedule` or `/schedule-restart` on the scraping service without explicit approval.
3. Every scrape job needs `whitelistedAreas` set, or it scrapes with no geographic limit.
4. Verify every write by re-reading live.
5. Never print a credential — reference the file path.
6. Linear writes go through **john** (`email-forward@cohesiveapp.com`), never kyle.

⚠️ Known exposures: the scraping service takes unauthenticated writes · blob storage is
world-readable and `/jobs` publishes the keys · a production DB password sits in plain text in
`memory/reference_interested_leads_billing_count.md`. Flag these; don't quietly depend on them."""
    out(body)


def out(context):
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "SessionStart",
            "additionalContext": context,
        },
        "suppressOutput": True,
    }))


if __name__ == "__main__":
    main()
