#!/usr/bin/env python3
"""Cohesive prospecting assignments, one per campaign, driven from an onboarding ticket.

Automates https://extension.cohesiveapp.com/agents/prospect:
  New Assignment -> Google Maps -> Skip -> Area Search -> Expand Query -> Continue
  -> Launch Assignment (job name, dedup, stored/overridden query, toggles,
     whitelisted areas/industries, blocklisted industries) -> Submit

A client has 1-6 campaigns. Every campaign is a separate assignment with its own areas,
verticals and type. Nothing carries between them.

WHY A SPEC FILE. Rule 1 makes the onboarding ticket the source of truth and rule 16 says
never guess. Parsing per-campaign verticals, areas and type out of free-text ticket prose
is exactly where a guess would creep in, so that judgement is made once, in the open, in
a reviewable JSON file - never silently inside a browser run.

  1. python3 prospect_assignment.py --scaffold COH2-175438
       reads the ticket, writes campaign_specs/COH2-175438.json with what it could find
       and nulls where the ticket does not say. It never invents a value.
  2. Fill the nulls from the ticket. Anything still null is a hard stop.
  3. python3 prospect_assignment.py --run COH2-175438            # dry run
  4. python3 prospect_assignment.py --run COH2-175438 --apply    # submits

Submitting queues a real scrape. Dry run is the default and --apply is required.

When the run finishes, the job names that actually submitted are posted to the onboarding
ticket as a single comment:

    CHECK SCRAPE:
    (CJ) campaign one
    (CJ) campaign two

Setup: Chrome signed in to extension.cohesiveapp.com, started with
  --remote-debugging-port=9222

  NOTE: Chrome 136+ refuses remote debugging on the DEFAULT profile - the port silently never
  opens. Pass an explicit --user-data-dir, or drive the page another way.

Two controls on the Launch page are different widgets and must not be treated alike:
  Campaigns to dedup against   -> DIV trigger, checkbox list, options "Org - Campaign"
  Stored/overridden campaign   -> BUTTON that becomes a typeahead INPUT, options are the bare
                                  campaign name in div.cursor-pointer
Never dismiss either with Escape (destroys the modal) or a body click (drops the selections).
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC_DIR = ROOT / "campaign_specs"
VAULT = Path.home() / "Documents" / "Obsidian Vault" / "COHAI"

PROSPECT_URL = "https://extension.cohesiveapp.com/agents/prospect"
GRAPHQL = "https://api.linear.app/graphql"
TEAM_KEY = "COH2"
JOB_PREFIX = "(CJ)"
BLOCKED_MARKER = "<!-- automation-blocked -->"
CHECK_SCRAPE_HEADER = "CHECK SCRAPE:"

# Placeholders are the only stable hooks - this app ships no data-testid, name or id.
PH_AREAS = "e.g: 'New York, NY; San Francisco, California; Seattle, WA'"
PH_INDUSTRIES = "e.g: cleaning services; hair salons; restaurants"
PH_JOB_NAME = "Enter job name..."
PH_SUBTASKS = "Enter your query here..."
PH_LINEAR = "Enter your Linear ticket URL (optional)"
PH_WL_AREAS = "Enter your whitelisted areas here (optional)"
PH_WL_INDUSTRIES = "Enter your whitelisted industries (optional)"
PH_BL_INDUSTRIES = "Enter your blocklisted industries (optional)"
PH_DROPDOWN_SEARCH = "Search..."
PH_STORED = "Select campaign whose query will be stored or overriden"

TOGGLE_EXCLUDE_OUTLOOK = "Exclude Outlook emails"
TOGGLE_MULTI_CONTACT = "Get multiple contacts per company"

CAMPAIGN_TYPES = ["commercial", "repm", "movein_moveout", "other"]
MULTI_CONTACT_TYPES = {"repm", "movein_moveout"}

NICHE_BLOCKLISTS = {
    "cleaning": "Cleaning Blocklisted.md",
    "roofing": "Roofing Blocklisted.md",
    "landscaping": "Landscaping Blocklisted.md",
    "pest control": "Pest Control Blocklisted.md",
}


class Stop(Exception):
    """Any condition where rule 16 says stop and flag rather than guess."""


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
            raise Stop("Linear API error: " + json.dumps(d["errors"])[:300])
        return d
    raise Stop("Linear API unreachable")


def load_ticket(ident: str):
    m = re.search(r"(\d+)\s*$", ident.strip())
    if not m:
        raise Stop(f"Cannot read a ticket number from {ident!r}")
    q = """query($f: IssueFilter) { issues(filter: $f, first: 5) { nodes {
      id identifier title description url
      comments(first: 80) { nodes { body } } } } }"""
    nodes = gql(q, {"f": {"number": {"eq": int(m.group(1))},
                          "team": {"key": {"eq": TEAM_KEY}}}})["data"]["issues"]["nodes"]
    if not nodes:
        raise Stop(f"{ident} not found in {TEAM_KEY}")
    return nodes[0]


def post_check_scrape(ticket, job_names: list[str], apply: bool) -> bool:
    """One comment per ticket listing the jobs that were actually submitted.

    Format is fixed:

        CHECK SCRAPE:
        (CJ) campaign one
        (CJ) campaign two

    Only submitted jobs go in. A campaign that stopped and flagged must never appear here
    or somebody goes looking for a scrape that was never queued.
    """
    if not job_names:
        return False
    # Two trailing spaces before each newline is a CommonMark hard break. Linear already
    # treats a bare newline as a line break, so this is a no-op there and a guarantee
    # anywhere stricter - without it the whole thing can render as one run-on line.
    body = "  \n".join([CHECK_SCRAPE_HEADER] + list(job_names))
    if not apply:
        print("\n  would post to " + ticket["identifier"] + ":")
        for line in body.splitlines():
            print(f"    | {line}")
        return False
    ok = gql("""mutation($i: String!, $b: String!) {
      commentCreate(input: {issueId: $i, body: $b}) { success } }""",
             {"i": ticket["id"], "b": body})["data"]["commentCreate"]["success"]
    print(f"\n  posted CHECK SCRAPE to {ticket['identifier']} "
          f"with {len(job_names)} job name(s): {ok}")
    return bool(ok)


def flag(ticket, reason: str, apply: bool) -> None:
    body = (f"{BLOCKED_MARKER}\n"
            f"**Prospect assignment stopped - flagged for manual review.**\n\n{reason}\n\n"
            f"No assignment was submitted. _Raised by `scripts/prospect_assignment.py`._")
    if not apply:
        print(f"      would flag ticket: {reason}")
        return
    gql("""mutation($i: String!, $b: String!) {
      commentCreate(input: {issueId: $i, body: $b}) { success } }""",
        {"i": ticket["id"], "b": body})


# ------------------------------------------------------------------ helpers

def semi(values) -> str:
    """`a; b; c` - deduplicated case-insensitively, first occurrence wins, order kept."""
    seen, out = set(), []
    for v in values:
        for part in re.split(r"[;\n]", str(v)):
            part = part.strip().strip(",")
            if not part:
                continue
            k = part.lower()
            if k not in seen:
                seen.add(k)
                out.append(part)
    return "; ".join(out)


def vault_blocklist(niche: str) -> list[str]:
    """Read a niche blocklist note straight off disk. Empty note is not 'nothing to exclude'."""
    key = (niche or "").strip().lower()
    if not key:
        return []
    fn = NICHE_BLOCKLISTS.get(key)
    if not fn:
        raise Stop(f"No vault blocklist note exists for niche {niche!r}. Blocklists/ holds "
                   f"only {', '.join(sorted(NICHE_BLOCKLISTS))}. That is a gap, not an "
                   f"instruction to exclude nothing - fill the note or clear blocklist_niche "
                   f"deliberately.")
    path = VAULT / "Blocklists" / fn
    if not path.exists():
        raise Stop(f"Vault blocklist note missing: {path}")
    for line in path.read_text().splitlines():
        s = line.strip()
        if s and not s.startswith("#") and not s.startswith("[[") and ";" in s:
            return [t.strip() for t in s.split(";") if t.strip()]
    raise Stop(f"Vault blocklist note {fn} has no term list - it is empty, which means "
               f"'not filled in yet', not 'nothing to exclude'.")


# ------------------------------------------------------------------ spec

SPEC_TEMPLATE_CAMPAIGN = {
    "campaign_name": None,
    "campaign_organization": None,
    "campaign_type": None,
    "areas": [],
    "verticals": [],
    "whitelisted_areas": [],
    "client_excluded_industries": [],
    "blocklist_niche": None,
    "dedup_campaigns": [],
    "stored_query_campaign": None,
    "dedup_search": None,      # what to type in the dedup Search box; defaults to the org
    "stored_search": None,     # what to type in the stored typeahead; defaults to the campaign name
    "skip": False,
}


def scaffold(ident: str) -> Path:
    ticket = load_ticket(ident)
    text = (ticket["description"] or "") + "\n" + "\n".join(
        c["body"] for c in ticket["comments"]["nodes"])

    # Campaign names as I have posted them on these tickets: | Name | **`3937374`** |
    found = []
    for m in re.finditer(r"\|\s*([^|\n]{4,80}?)\s*\|\s*\*{0,2}`?(\d{7})`?\*{0,2}\s*\|", text):
        name, cid = m.group(1).strip(), m.group(2)
        if name.lower() in ("campaign", "name") or not name:
            continue
        if not any(f["_campaign_id"] == cid for f in found):
            found.append({"_campaign_id": cid, "_seen_as": name})

    campaigns = []
    for f in found:
        c = dict(SPEC_TEMPLATE_CAMPAIGN)
        c["_campaign_id"] = f["_campaign_id"]
        c["_seen_as"] = f["_seen_as"]
        campaigns.append(c)

    spec = {
        "_README": [
            "Every null and every empty list is a HARD STOP - fill it from the onboarding "
            "ticket, or set skip:true for campaigns this run should not touch.",
            "campaign_type must be one of: " + ", ".join(CAMPAIGN_TYPES),
            "campaign_organization must be the PLATFORM org string EXACTLY as it appears left "
            "of the em dash in the campaign picker, including any whitelabel suffix - e.g. "
            "'True North Craftsmen (Taylor) (workhorse gp)', not 'True North Craftsmen (Taylor)'. "
            "The org check compares it verbatim and refuses anything else.",
            "dedup_campaigns is normally EVERY campaign of this client, so leads are not "
            "duplicated across the client's own campaigns.",
            "dedup_search / stored_search are what gets typed into each picker's search box; "
            "leave null to default to the org and the campaign name respectively. Use a distinct "
            "search term when the org name is ambiguous - 'True North' alone also matches the "
            "unrelated client True North Cleaning.",
            "areas use 'City, ST' and are semicolon-joined by the script.",
            "blocklist_niche is only read for campaign_type 'commercial'; leave null otherwise.",
            "_campaign_id and _seen_as are hints from the ticket, not authoritative.",
        ],
        "ticket": ticket["identifier"],
        "ticket_url": ticket["url"],
        "ticket_title": ticket["title"],
        "campaigns": campaigns or [dict(SPEC_TEMPLATE_CAMPAIGN)],
    }
    SPEC_DIR.mkdir(exist_ok=True)
    path = SPEC_DIR / f"{ticket['identifier']}.json"
    path.write_text(json.dumps(spec, indent=2))
    return path


def validate(spec: dict) -> list[dict]:
    """Return the campaigns to run. Anything unresolved raises rather than proceeding."""
    out = []
    for i, c in enumerate(spec.get("campaigns", []), 1):
        if c.get("skip"):
            continue
        label = c.get("campaign_name") or c.get("_seen_as") or f"campaign #{i}"
        missing = [k for k in ("campaign_name", "campaign_organization", "campaign_type",
                               "stored_query_campaign") if not c.get(k)]
        for k in ("areas", "verticals", "whitelisted_areas"):
            if not c.get(k):
                missing.append(k)
        if missing:
            raise Stop(f"{label}: missing {', '.join(missing)}. The onboarding ticket must "
                       f"supply these; not guessing.")
        if c["campaign_type"] not in CAMPAIGN_TYPES:
            raise Stop(f"{label}: campaign_type {c['campaign_type']!r} is not one of "
                       f"{CAMPAIGN_TYPES}")
        out.append(c)
    if not out:
        raise Stop("No campaigns to process - every entry is missing or skipped.")
    return out


def blocklist_for(c: dict) -> str:
    """Rule 11 - commercial only, client exclusions plus the vault niche list, deduped."""
    if c["campaign_type"] != "commercial":
        return ""
    terms = list(c.get("client_excluded_industries") or [])
    if c.get("blocklist_niche"):
        terms += vault_blocklist(c["blocklist_niche"])
    return semi(terms)


# ------------------------------------------------------------------ page helpers

def must(locator, what: str, timeout: int = 20000):
    """Rule 16 - a required UI element that cannot be found is a stop, never a skip."""
    try:
        locator.wait_for(state="visible", timeout=timeout)
    except Exception:
        raise Stop(f"Required UI element not found: {what}")
    return locator


def set_text(page, placeholder: str, value: str, what: str):
    el = must(page.locator(f'[placeholder="{placeholder}"]').first, what)
    el.fill("")
    el.fill(value)
    back = el.input_value()
    if back.strip() != value.strip():
        raise Stop(f"{what} did not take the value - wanted {value[:60]!r}, got {back[:60]!r}")
    return back


def toggle_state(page, label: str) -> bool:
    row = page.locator("div").filter(has_text=re.compile(rf"^{re.escape(label)}$")).last
    box = page.locator("input.react-toggle-screenreader-only")
    # anchor on the label's own row; react-toggle keeps true state in a hidden checkbox
    handle = page.evaluate(
        """(lbl) => {
          const n = [...document.querySelectorAll('*')].find(e => e.children.length===0
                    && e.innerText && e.innerText.trim() === lbl);
          if (!n) return null;
          const row = n.parentElement;
          const inp = row && row.querySelector('input.react-toggle-screenreader-only');
          return inp ? inp.checked : null;
        }""", label)
    if handle is None:
        raise Stop(f"Toggle not found: {label}")
    return bool(handle)


def set_toggle(page, label: str, want: bool):
    cur = toggle_state(page, label)
    if cur != want:
        page.evaluate(
            """(lbl) => {
              const n = [...document.querySelectorAll('*')].find(e => e.children.length===0
                        && e.innerText && e.innerText.trim() === lbl);
              const row = n.parentElement;
              const t = row.querySelector('.react-toggle');
              (t || row.querySelector('input.react-toggle-screenreader-only')).click();
            }""", label)
        page.wait_for_timeout(600)
    got = toggle_state(page, label)
    if got != want:
        raise Stop(f"Toggle {label!r} is {got}, wanted {want}")
    return got


def select_dedup_campaigns(page, org: str, wanted: list[str], search_term: str):
    """`Campaigns to dedup against` - a DIV trigger opening a multi-select checkbox list.

    Options render as `Organization — Campaign Name`. The org side is checked explicitly so a
    similarly named campaign belonging to another client cannot be selected: searching
    "True North" alone returns both True North Craftsmen and True North Cleaning.

    Closed by clicking its own trigger again. NOT by Escape (destroys the whole modal) and NOT
    by clicking the page body (silently discards the selections).
    """
    trigger = page.get_by_text("Select campaigns to dedup against", exact=True).last
    must(trigger, "Campaigns to dedup against trigger")
    trigger.click()
    page.wait_for_timeout(1200)

    search = must(page.locator(f'[placeholder="{PH_DROPDOWN_SEARCH}"]').first, "dedup search box")
    search.fill(search_term)
    page.wait_for_timeout(1800)

    rows = page.locator("label.cursor-pointer")
    picked, refused = [], set()
    for i in range(rows.count()):
        row = rows.nth(i)
        text = row.inner_text().strip()
        if "\u2014" not in text:
            continue
        left, right = [x.strip() for x in text.split("\u2014", 1)]
        if left.lower() != org.strip().lower():
            refused.add(left)
            continue
        box = row.locator('input[type="checkbox"]')
        if box.count() and not box.first.is_checked():
            row.click()
            page.wait_for_timeout(350)
        picked.append(right)

    trigger.click()                      # close via the trigger, never Escape
    page.wait_for_timeout(1000)

    missing = [w for w in wanted if w not in picked] if wanted else []
    if missing:
        raise Stop(f"Dedup: no campaign named {missing!r} under organization {org!r}")
    if not picked:
        raise Stop(f"Dedup: nothing matched organization {org!r} for search {search_term!r}")
    return picked, sorted(refused)


def select_stored_campaign(page, campaign_name: str, search_term: str):
    """`Select campaign whose query will be stored or overriden` - NOT a dropdown.

    It is a BUTTON that is replaced by a typeahead INPUT when clicked; the input's placeholder
    is the same string as the button label. Suggestions then render as `div.cursor-pointer`
    holding the BARE campaign name, with no `Organization — ` prefix. Waiting for
    `label.cursor-pointer` here makes a perfectly working control look dead.
    """
    button = page.locator("button", has_text="Select campaign whose query will be stored").first
    must(button, "stored/overridden trigger button")
    button.click()
    page.wait_for_timeout(1200)

    box = page.locator(f'[placeholder="{PH_STORED}"]')
    try:
        box.first.wait_for(state="visible", timeout=8000)
    except Exception:
        raise Stop("Stored/overridden: the typeahead input did not appear after clicking the "
                   "trigger. Do not treat this as 'no options' - the control is a button that "
                   "swaps itself for an input.")
    box.first.fill(search_term)
    page.wait_for_timeout(2000)

    option = page.locator("div.cursor-pointer").filter(has_text=campaign_name)
    exact = None
    for i in range(option.count()):
        if option.nth(i).inner_text().strip() == campaign_name:
            exact = option.nth(i)
            break
    if exact is None:
        raise Stop(f"Stored/overridden: no exact suggestion for {campaign_name!r} "
                   f"(searched {search_term!r})")
    exact.click()
    page.wait_for_timeout(1500)

    shown = page.locator("div.w-full.relative.inline-block").filter(has_text=campaign_name)
    if shown.count() == 0:
        raise Stop(f"Stored/overridden did not take {campaign_name!r} after selection")
    return campaign_name


# ------------------------------------------------------------------ one campaign

def run_campaign(page, ticket, c: dict, apply: bool):
    name = c["campaign_name"]
    org = c["campaign_organization"]
    ctype = c["campaign_type"]
    job_name = f"{JOB_PREFIX} {name}"
    areas = semi(c["areas"])
    verticals = semi(c["verticals"])
    wl_areas = semi(c["whitelisted_areas"])
    wl_inds = semi(c["verticals"])
    bl_inds = blocklist_for(c)
    multi_contact = ctype in MULTI_CONTACT_TYPES

    print(f"\n  {'-' * 86}\n  {name}  [{ctype}]  org={org}")
    print(f"    job name           : {job_name}")
    print(f"    areas              : {areas[:90]}")
    print(f"    verticals          : {verticals[:90]}")
    print(f"    whitelisted areas  : {wl_areas[:90]}")
    print(f"    whitelisted inds   : {wl_inds[:90]}")
    print(f"    blocklisted inds   : {bl_inds[:90] if bl_inds else '(none - not commercial)'}")
    print(f"    exclude outlook    : OFF (always)")
    print(f"    multiple contacts  : {'ON' if multi_contact else 'OFF'}")
    print(f"    dedup against      : {c['dedup_campaigns']}")
    print(f"    stored/overridden  : {c['stored_query_campaign']}")

    if not apply:
        print("    DRY RUN - not opening the assignment form")
        return job_name

    # 2 - new assignment, google maps, skip
    page.goto(PROSPECT_URL, wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    must(page.get_by_role("button", name="New Assignment"), "New Assignment button").click()
    must(page.get_by_text("Google Maps", exact=True), "Google Maps job type").click()
    page.wait_for_timeout(1500)
    must(page.get_by_role("button", name="Skip"), "Skip button").click()
    page.wait_for_timeout(1500)

    # 3 - area search
    must(page.get_by_text("Area Search", exact=True), "Area Search tab").click()
    page.wait_for_timeout(800)
    set_text(page, PH_AREAS, areas, "Enter your areas")
    set_text(page, PH_INDUSTRIES, verticals, "Enter your industries")

    # 4 - expand query, then the subtask gate
    must(page.get_by_role("button", name="Expand Query"), "Expand Query button").click()
    # On Generate Task the subtask box is the one with NO placeholder; index 2 only as a fallback.
    blanks = page.locator("textarea:not([placeholder])")
    subtask = blanks.first if blanks.count() else page.locator("textarea").nth(2)
    filled = ""
    for _ in range(40):                      # up to ~60s
        page.wait_for_timeout(1500)
        filled = (subtask.input_value() or "").strip()
        if filled:
            break
    if not filled:
        raise Stop("Subtask did not populate after Expand Query, so the query was not "
                   "expanded. Continue was not clicked.")
    print(f"    subtask populated  : {len(filled)} chars")
    must(page.get_by_role("button", name="Continue"), "Continue button").click()
    page.wait_for_timeout(2500)

    # 5 - launch assignment
    # Stable text fields and toggles first, then the two pickers. Proven order from the
    # 2026-09-28 live run; doing the pickers first leaves them easy to clobber.
    set_text(page, PH_JOB_NAME, job_name, "Job name")
    set_text(page, PH_LINEAR, ticket["url"], "Linear ticket URL")
    set_text(page, PH_WL_AREAS, wl_areas, "Whitelisted areas")
    set_text(page, PH_WL_INDUSTRIES, wl_inds, "Whitelisted industries")
    if bl_inds:
        set_text(page, PH_BL_INDUSTRIES, bl_inds, "Blocklisted industries")

    set_toggle(page, TOGGLE_EXCLUDE_OUTLOOK, False)
    set_toggle(page, TOGGLE_MULTI_CONTACT, multi_contact)

    picked, refused = select_dedup_campaigns(page, org, c["dedup_campaigns"],
                                             c.get("dedup_search") or org)
    out_note = f"dedup {len(picked)} selected"
    if refused:
        out_note += f", refused other orgs: {', '.join(refused)}"
    print(f"    {out_note}")
    select_stored_campaign(page, c["stored_query_campaign"],
                           c.get("stored_search") or c["stored_query_campaign"])

    # 15 - read everything back before submitting
    checks = {
        "job name": (page.locator(f'[placeholder="{PH_JOB_NAME}"]').input_value(), job_name),
        "whitelisted areas": (page.locator(f'[placeholder="{PH_WL_AREAS}"]').input_value(), wl_areas),
        "whitelisted industries": (page.locator(f'[placeholder="{PH_WL_INDUSTRIES}"]').input_value(), wl_inds),
    }
    for what, (got, want) in checks.items():
        if got.strip() != want.strip():
            raise Stop(f"Validation failed on {what}: {got[:60]!r} != {want[:60]!r}")
    if page.locator("button", has_text="Select campaign whose query will be stored").count():
        raise Stop("Stored/overridden campaign is still unset at submit time - the trigger is "
                   "still a button, so nothing was selected")
    if toggle_state(page, TOGGLE_EXCLUDE_OUTLOOK) is not False:
        raise Stop("Exclude Outlook emails is still on at submit time")
    if toggle_state(page, TOGGLE_MULTI_CONTACT) is not multi_contact:
        raise Stop("Get multiple contacts per company is not in the required state")
    print("    validation         : all fields read back correctly")

    must(page.get_by_role("button", name="Submit"), "Submit button").click()
    page.wait_for_timeout(4000)
    print(f"    SUBMITTED          : {job_name}")
    return job_name


# ------------------------------------------------------------------ main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scaffold", metavar="TICKET", help="write a spec skeleton and exit")
    ap.add_argument("--run", metavar="TICKET", help="run the spec for this ticket")
    ap.add_argument("--only", help="comma-separated campaign names to process")
    ap.add_argument("--cdp-url", default="http://localhost:9222")
    ap.add_argument("--apply", action="store_true", help="actually submit (default: dry run)")
    a = ap.parse_args()

    if a.scaffold:
        path = scaffold(a.scaffold)
        spec = json.loads(path.read_text())
        print(f"Wrote {path}")
        print(f"{len(spec['campaigns'])} campaign slot(s) from the ticket. Fill every null "
              f"from the ticket before --run; nulls are a hard stop.")
        return 0

    if not a.run:
        ap.error("give --scaffold TICKET or --run TICKET")

    path = SPEC_DIR / f"{a.run}.json"
    if not path.exists():
        sys.exit(f"No spec at {path}. Run --scaffold {a.run} first.")
    spec = json.loads(path.read_text())
    ticket = load_ticket(a.run)

    print(f"{ticket['identifier']}  {ticket['title'][:70]}")
    print("DRY RUN - nothing will be submitted.\n" if not a.apply
          else "APPLYING - assignments will be submitted, which queues real scrapes.\n")

    try:
        campaigns = validate(spec)
    except Stop as e:
        print(f"  STOP - {e}")
        flag(ticket, str(e), a.apply)
        return 1

    if a.only:
        wanted = {s.strip().lower() for s in a.only.split(",")}
        campaigns = [c for c in campaigns if c["campaign_name"].lower() in wanted]

    from playwright.sync_api import sync_playwright
    done, stopped, submitted_jobs = 0, [], []
    with sync_playwright() as pw:
        browser = ctx = None
        if a.apply:
            browser = pw.chromium.connect_over_cdp(a.cdp_url)
            ctx = browser.contexts[0]
        for c in campaigns:
            page = ctx.new_page() if ctx else None
            try:
                job_name = run_campaign(page, ticket, c, a.apply)
                if job_name:
                    submitted_jobs.append(job_name)
                done += 1
            except Stop as e:
                print(f"    STOP - {e}")
                flag(ticket, f"Campaign **{c['campaign_name']}**: {e}", a.apply)
                stopped.append((c["campaign_name"], str(e)))
            except Exception as e:
                msg = f"{type(e).__name__}: {e}"
                print(f"    STOP - {msg}")
                flag(ticket, f"Campaign **{c['campaign_name']}**: {msg}", a.apply)
                stopped.append((c["campaign_name"], msg))
            finally:
                if page:
                    page.close()
        if browser:
            browser.close()

    # every campaign is done - one comment, listing only what actually submitted
    post_check_scrape(ticket, submitted_jobs, a.apply)

    print(f"\n{'=' * 90}")
    verb = "would process" if not a.apply else "submitted"
    print(f"{verb} {done} · stopped and flagged {len(stopped)}")
    for n, r in stopped:
        print(f"  {n}: {r[:100]}")
    if not a.apply and done:
        print("\nDry run. Re-run with --apply to submit.")
    return 1 if stopped else 0


if __name__ == "__main__":
    sys.exit(main())
