#!/usr/bin/env python3
"""Keep the "John Automation Blocked" sheet in step with Linear.

Adds a row when a ticket is blocked, removes it once the ticket is Done. The sheet is a
mirror of Linear, never a second source of truth - every run recomputes the whole desired
state and diffs it against what is there, so a missed run self-heals on the next one.

Sheet: https://docs.google.com/spreadsheets/d/1gQWs19UNVsefZC082tOLVX_tmpYEViLGc5ppVHcuTVs
Columns: Ticket | Why is it Blocked

WHAT COUNTS AS BLOCKED
  A ticket is blocked when its most recent automation comment carries the marker
  <!-- automation-blocked --> (written by prospect_assignment.py and clerk_onboarding.py),
  or matches one of the legacy flag headers below, AND the ticket is not in a closed state.
  Nothing is inferred from prose - if no script flagged it, it is not blocked.

  A ticket LEAVES the sheet when it reaches Done, Canceled or Duplicate, or when a later
  comment supersedes the flag (see RESOLUTION_MARKERS).

WRITING TO THE SHEET
  A standalone script cannot use the Claude Google connector, so it needs its own credential:
    * service account (preferred): set GOOGLE_APPLICATION_CREDENTIALS to the JSON key path and
      share the sheet with that service account's email as Editor
    * or OAuth desktop: put client_secret.json beside this script; a token is cached next to it
  With neither configured the script still computes the full diff and writes it to
  blocked_sheet_pending.csv so nothing is lost - it just cannot push.

Usage
  blocked_sheet_sync.py                 # dry run - show the diff
  blocked_sheet_sync.py --apply         # write the sheet
  blocked_sheet_sync.py --csv out.csv   # emit the desired state, no Google needed
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SHEET_ID = "1gQWs19UNVsefZC082tOLVX_tmpYEViLGc5ppVHcuTVs"
SHEET_TAB = "Sheet1"
HEADERS = ["Ticket", "Why is it Blocked"]
TEAM_KEY = "COH2"
GRAPHQL = "https://api.linear.app/graphql"
ASSIGNEE = "email-forward@cohesiveapp.com"

BLOCKED_MARKER = "<!-- automation-blocked -->"
LEGACY_FLAG_HEADERS = [
    "**Prospect assignment stopped - flagged for manual review.**",
    "**Clerk onboarding stopped - flagged for manual review.**",
]
# A later comment containing any of these clears the block even if the state is still open.
RESOLUTION_MARKERS = ["created clerk", "CHECK SCRAPE:"]

CLOSED_STATES = {"done", "canceled", "cancelled", "duplicate"}
SCAN_DAYS = 120


# ------------------------------------------------------------------ Linear

def gql(query: str, variables: dict | None = None, tries: int = 4):
    key = os.environ.get("LINEAR_API_KEY")
    if not key:
        sys.exit("LINEAR_API_KEY is not set")
    payload = json.dumps({"query": query, "variables": variables or {}})
    for attempt in range(tries):
        p = subprocess.run(["curl", "-sS", "--max-time", "120", "-X", "POST", GRAPHQL,
                            "-H", "Content-Type: application/json",
                            "-H", "Authorization: " + key, "-d", payload],
                           capture_output=True, text=True)
        try:
            d = json.loads(p.stdout)
        except Exception:
            time.sleep(2 + attempt)
            continue
        if "errors" in d:
            sys.exit("Linear API error: " + json.dumps(d["errors"])[:400])
        return d
    sys.exit("Linear API unreachable")


def fetch_candidates():
    """Every ticket that could plausibly be on the sheet, open or recently closed."""
    q = """query($f: IssueFilter, $a: String) {
      issues(filter: $f, first: 200, after: $a) {
        pageInfo { hasNextPage endCursor }
        nodes { identifier title url state { name }
                comments(first: 60) { nodes { createdAt body } } } } }"""
    import datetime as dt
    since = (dt.datetime.now(dt.UTC) - dt.timedelta(days=SCAN_DAYS)).strftime("%Y-%m-%dT%H:%M:%SZ")
    f = {"team": {"key": {"eq": TEAM_KEY}},
         "assignee": {"email": {"eq": ASSIGNEE}},
         "updatedAt": {"gte": since}}
    out, cursor = [], None
    while True:
        page = gql(q, {"f": f, "a": cursor})["data"]["issues"]
        out += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return out
        cursor = page["pageInfo"]["endCursor"]


def first_line(text: str) -> str:
    """The headline reason, cleaned for a spreadsheet cell."""
    body = re.sub(re.escape(BLOCKED_MARKER), "", text or "")
    for line in body.splitlines():
        s = re.sub(r"[*_`#>]", "", line).strip()
        if not s:
            continue
        # skip the flag headers themselves - the reason is the line after them
        if s.lower().startswith(("prospect assignment stopped", "clerk onboarding stopped",
                                 "blocked - flagged for the automation sheet",
                                 "billing split out", "clerk onboarding stopped")):
            continue
        s = re.sub(r"\s+", " ", s)
        return s[:300]
    return "Flagged by automation, no reason recorded"


def blocked_reason(issue):
    """Latest flag wins; a later resolution comment clears it. Returns None if not blocked."""
    flag = None
    for c in issue["comments"]["nodes"]:          # chronological
        body = c["body"] or ""
        if BLOCKED_MARKER in body or any(h in body for h in LEGACY_FLAG_HEADERS):
            flag = first_line(body)
        elif flag and any(m in body for m in RESOLUTION_MARKERS):
            flag = None                            # superseded by a success comment
    return flag


def desired_rows():
    rows, closed_but_flagged = [], []
    for issue in fetch_candidates():
        reason = blocked_reason(issue)
        if not reason:
            continue
        if issue["state"]["name"].strip().lower() in CLOSED_STATES:
            closed_but_flagged.append(issue["identifier"])
            continue                               # Done -> stays off the sheet
        rows.append([issue["url"], reason])
    rows.sort(key=lambda r: -int(r[0].rstrip("/").split("-")[-1].split("/")[0])
              if r[0].rstrip("/").split("-")[-1].split("/")[0].isdigit() else 0)
    return rows, closed_but_flagged


# ------------------------------------------------------------------ Sheets

def sheets_service():
    """Service account first, then OAuth desktop. None when neither is configured."""
    try:
        from googleapiclient.discovery import build
    except ImportError:
        return None, ("google-api-python-client is not installed - "
                      "pip install google-api-python-client google-auth google-auth-oauthlib")
    scopes = ["https://www.googleapis.com/auth/spreadsheets"]
    sa = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if sa and Path(sa).exists():
        from google.oauth2 import service_account
        creds = service_account.Credentials.from_service_account_file(sa, scopes=scopes)
        return build("sheets", "v4", credentials=creds), None
    secret = HERE / "client_secret.json"
    if secret.exists():
        from google_auth_oauthlib.flow import InstalledAppFlow
        from google.oauth2.credentials import Credentials
        token = HERE / "sheets_token.json"
        creds = Credentials.from_authorized_user_file(str(token), scopes) if token.exists() else None
        if not creds or not creds.valid:
            creds = InstalledAppFlow.from_client_secrets_file(str(secret), scopes).run_local_server(port=0)
            token.write_text(creds.to_json())
        return build("sheets", "v4", credentials=creds), None
    return None, ("no Google credential found - set GOOGLE_APPLICATION_CREDENTIALS to a service "
                  "account key (and share the sheet with it as Editor), or drop client_secret.json "
                  "next to this script")


def read_sheet(svc):
    res = svc.spreadsheets().values().get(
        spreadsheetId=SHEET_ID, range=f"{SHEET_TAB}!A:B").execute()
    values = res.get("values", [])
    body = [r for r in values[1:] if any((c or "").strip() for c in r)]
    return [[(r[0] if len(r) > 0 else ""), (r[1] if len(r) > 1 else "")] for r in body]


def write_sheet(svc, rows):
    svc.spreadsheets().values().clear(
        spreadsheetId=SHEET_ID, range=f"{SHEET_TAB}!A2:B10000").execute()
    if rows:
        svc.spreadsheets().values().update(
            spreadsheetId=SHEET_ID, range=f"{SHEET_TAB}!A2",
            valueInputOption="USER_ENTERED", body={"values": rows}).execute()
    # re-read to verify (hard rule 4)
    return read_sheet(svc)


def key_of(row):
    """Match rows on the ticket identifier, however the cell is formatted."""
    m = re.search(r"(COH2-\d+)", row[0] or "")
    return m.group(1) if m else (row[0] or "").strip()


# ------------------------------------------------------------------ main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true", help="write the sheet (default: dry run)")
    ap.add_argument("--add", nargs=2, metavar=("TICKET", "REASON"),
                    help="record a block on a ticket: posts the flag comment to Linear so the "
                         "sheet picks it up on the next sync. Linear stays the source of truth.")
    ap.add_argument("--clear", metavar="TICKET",
                    help="mark a block resolved by posting a resolution comment")
    ap.add_argument("--csv", metavar="PATH", help="write the desired state to CSV and exit")
    a = ap.parse_args()

    if a.add:
        ident, reason = a.add
        n = re.search(r"(\d+)$", ident.strip())
        if not n:
            sys.exit(f"cannot read a ticket number from {ident!r}")
        node = gql("query($f: IssueFilter){issues(filter:$f,first:1){nodes{id identifier}}}",
                   {"f": {"number": {"eq": int(n.group(1))}, "team": {"key": {"eq": TEAM_KEY}}}}
                   )["data"]["issues"]["nodes"]
        if not node:
            sys.exit(f"{ident} not found")
        body = f"{BLOCKED_MARKER}\n**Blocked - flagged for the automation sheet.**\n\n{reason}"
        ok = gql("mutation($i:String!,$b:String!){commentCreate(input:{issueId:$i,body:$b}){success}}",
                 {"i": node[0]["id"], "b": body})["data"]["commentCreate"]["success"]
        print(f"flagged {node[0]['identifier']}: {ok}")
        if not a.apply:
            print("run again with --apply to push the sheet")
            return 0

    if a.clear:
        n = re.search(r"(\d+)$", a.clear.strip())
        node = gql("query($f: IssueFilter){issues(filter:$f,first:1){nodes{id identifier}}}",
                   {"f": {"number": {"eq": int(n.group(1))}, "team": {"key": {"eq": TEAM_KEY}}}}
                   )["data"]["issues"]["nodes"]
        if not node:
            sys.exit(f"{a.clear} not found")
        ok = gql("mutation($i:String!,$b:String!){commentCreate(input:{issueId:$i,body:$b}){success}}",
                 {"i": node[0]["id"], "b": "Block resolved - removing from the automation sheet. "
                                           "CHECK SCRAPE:"})["data"]["commentCreate"]["success"]
        print(f"cleared {node[0]['identifier']}: {ok}")

    rows, closed = desired_rows()
    print(f"Linear: {len(rows)} blocked ticket(s); {len(closed)} flagged-then-closed "
          f"(kept off the sheet)")
    if closed:
        print("  closed: " + ", ".join(closed[:12]) + ("…" if len(closed) > 12 else ""))

    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(HEADERS); w.writerows(rows)
        print(f"wrote {a.csv} ({len(rows)} rows)")
        return 0

    svc, why = sheets_service()
    if not svc:
        pending = HERE.parent / "blocked_sheet_pending.csv"
        with open(pending, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(HEADERS); w.writerows(rows)
        print(f"\nCannot reach Google Sheets: {why}")
        print(f"Desired state written to {pending} instead - nothing lost.")
        for t, r in rows[:15]:
            print(f"  {key_of([t,r]):<13} {r[:88]}")
        return 2

    current = read_sheet(svc)
    cur_keys = {key_of(r) for r in current}
    new_keys = {key_of(r) for r in rows}
    adds    = [r for r in rows if key_of(r) not in cur_keys]
    removes = [r for r in current if key_of(r) not in new_keys]
    changed = [r for r in rows if key_of(r) in cur_keys
               and next((c[1] for c in current if key_of(c) == key_of(r)), "") != r[1]]

    print(f"\nsheet has {len(current)} row(s) · add {len(adds)} · remove {len(removes)} · "
          f"reason changed {len(changed)}")
    for r in adds:    print(f"  + {key_of(r):<13} {r[1][:80]}")
    for r in removes: print(f"  - {key_of(r):<13} (now Done or no longer blocked)")
    for r in changed: print(f"  ~ {key_of(r):<13} {r[1][:80]}")

    if not (adds or removes or changed):
        print("\nSheet already matches Linear. Nothing to do.")
        return 0
    if not a.apply:
        print("\nDry run. Re-run with --apply to write.")
        return 0

    back = write_sheet(svc, rows)
    ok = {key_of(r) for r in back} == new_keys
    print(f"\nwrote {len(rows)} row(s); re-read {len(back)} · matches intended: {ok}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
