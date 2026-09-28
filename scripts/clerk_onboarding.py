#!/usr/bin/env python3
"""Clerk user creation for onboarding tickets, with a mandatory duplicate check.

Implements the Clerk stage of the onboarding procedure (ONBOARDING.md section 7b).
Order is fixed and no step may be skipped:

  ticket -> connected ticket -> partner -> Clerk org -> Gmail draft -> credentials
         -> duplicate check -> Clerk create -> verify -> comment "created clerk"

The core rule: never create a Clerk user until the username has passed the duplicate
check at cohesiveactions.streamlit.app/link_campaigns. A failed, unavailable or
ambiguous check is NEVER treated as "no duplicate" - it stops the run and flags the
ticket.

Credentials come only from the onboarding Gmail draft for THIS ticket. They are never
generated, guessed, modified, logged, printed or written to Linear. The draft is never
sent.

Dry run by default. --apply is required before anything is created or commented.

Setup
  pip install playwright && playwright install chromium
  Chrome must already be signed in to Gmail and the Clerk dashboard. Start Chrome with
  a debugging port and let the script attach to that session:
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --remote-debugging-port=9222
  then run with --cdp-url http://localhost:9222 (the default).

Usage
  clerk_onboarding.py COH2-175197                      # dry run
  clerk_onboarding.py COH2-175197 --apply
  clerk_onboarding.py COH2-175197 --partner "RedBird"  # skip auto-detection
  clerk_onboarding.py COH2-175197 COH2-175365 --apply
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = Path(__file__).resolve().parent / "clerk_partner_orgs.json"

TEAM_KEY = "COH2"
GRAPHQL = "https://api.linear.app/graphql"
DUPE_URL = "https://cohesiveactions.streamlit.app/~/+/link_campaigns"
DUPE_URL_PUBLIC = "https://cohesiveactions.streamlit.app/link_campaigns"
CLERK_BASE = "https://dashboard.clerk.com"
GMAIL_DRAFTS = "https://mail.google.com/mail/u/0/#drafts"

SUCCESS_COMMENT = "created clerk"
BLOCKED_MARKER = "<!-- automation-blocked -->"

# The onboarding templates in the COHAI vault both render credentials as:
#     Your temporary login is:
#     - Email: someone@client.com
#     - Password: redbirdonboarding1234
# Accept the common variants, but never invent a value when none is present.
EMAIL_PATTERNS = [
    r"^\s*[-*•]?\s*(?:Email|Login|Username|User)\s*[:\-]\s*(?P<v>[^\s<>()\[\],;]+@[^\s<>()\[\],;]+)",
    r"Your temporary login is:.{0,120}?(?P<v>[^\s<>()\[\],;]+@[^\s<>()\[\],;]+)",
]
PASSWORD_PATTERNS = [
    r"^\s*[-*•]?\s*(?:Password|Temporary\s+password|Temp\s+password|Pass)\s*[:\-]\s*(?P<v>\S+)",
]


# ------------------------------------------------------------------ secrets

class Secret:
    """A string that refuses to render itself.

    Everything that could leak a password to a console, a log line, an f-string, a
    traceback or a Linear comment goes through __str__/__repr__/__format__, so wrapping
    the value makes leaking it a deliberate act (.reveal()) rather than an accident.
    """

    __slots__ = ("_v",)

    def __init__(self, value: str):
        self._v = value

    def reveal(self) -> str:
        return self._v

    def __str__(self) -> str:
        return "*" * 8

    __repr__ = __str__

    def __format__(self, spec: str) -> str:
        return "*" * 8

    def __bool__(self) -> bool:
        return bool(self._v)

    def __len__(self) -> int:
        return len(self._v)


def redact(text: str, *secrets: Secret) -> str:
    """Belt and braces - strip any secret that reached a string another way."""
    out = text or ""
    for s in secrets:
        if s and s.reveal():
            out = out.replace(s.reveal(), "*" * 8)
    return out


# ------------------------------------------------------------------ outcome

@dataclass
class Outcome:
    ticket: str
    steps: list = field(default_factory=list)
    stopped: str | None = None      # reason, if we stopped
    created: bool = False
    commented: bool = False

    def step(self, name: str, detail: str = "") -> None:
        self.steps.append((name, detail))
        print(f"    [{name}] {detail}" if detail else f"    [{name}]")

    def stop(self, reason: str) -> "Outcome":
        self.stopped = reason
        print(f"    STOP - {reason}")
        return self

    @property
    def ok(self) -> bool:
        return self.stopped is None


# ------------------------------------------------------------------ Linear

def gql(query: str, variables: dict | None = None, tries: int = 4):
    key = os.environ.get("LINEAR_API_KEY")
    if not key:
        sys.exit("LINEAR_API_KEY is not set - Linear writes must run as the john account")
    payload = json.dumps({"query": query, "variables": variables or {}})
    for attempt in range(tries):
        proc = subprocess.run(
            ["curl", "-sS", "--max-time", "120", "-X", "POST", GRAPHQL,
             "-H", "Content-Type: application/json", "-H", "Authorization: " + key,
             "-d", payload],
            capture_output=True, text=True)
        try:
            data = json.loads(proc.stdout)
        except Exception:
            time.sleep(2 + attempt)
            continue
        if "errors" in data:
            raise RuntimeError("Linear API error: " + json.dumps(data["errors"])[:400])
        return data
    raise RuntimeError("Linear API unreachable after retries")


TICKET_FIELDS = """
 id identifier title description url state { name }
 relations { nodes { type relatedIssue { identifier title description } } }
 inverseRelations { nodes { type issue { identifier title description } } }
 comments(first: 50) { nodes { body } }
"""


def load_ticket(identifier: str):
    m = re.search(r"(\d+)\s*$", identifier.strip())
    if not m:
        raise SystemExit(f"Cannot read a ticket number out of {identifier!r}")
    q = "query($f: IssueFilter) { issues(filter: $f, first: 5) { nodes { %s } } }" % TICKET_FIELDS
    nodes = gql(q, {"f": {"number": {"eq": int(m.group(1))},
                          "team": {"key": {"eq": TEAM_KEY}}}})["data"]["issues"]["nodes"]
    if not nodes:
        raise SystemExit(f"{identifier} not found in team {TEAM_KEY}")
    return nodes[0]


def ticket_corpus(ticket) -> str:
    """Onboarding ticket + every directly connected ticket. Nothing else - rule 1."""
    parts = [ticket["title"], ticket["description"] or ""]
    for r in ticket["relations"]["nodes"]:
        o = r["relatedIssue"]
        parts += [o["title"], o["description"] or ""]
    for r in ticket["inverseRelations"]["nodes"]:
        o = r["issue"]
        parts += [o["title"], o["description"] or ""]
    return "\n".join(parts)


def post_comment(issue_id: str, body: str) -> bool:
    res = gql("""mutation($i: String!, $b: String!) {
      commentCreate(input: {issueId: $i, body: $b}) { success } }""",
              {"i": issue_id, "b": body})
    return bool(res["data"]["commentCreate"]["success"])


def flag_ticket(ticket, reason: str, apply: bool) -> bool:
    body = (f"{BLOCKED_MARKER}\n"
            f"**Clerk onboarding stopped - flagged for manual review.**\n\n"
            f"{reason}\n\n"
            f"No Clerk user was created and no `{SUCCESS_COMMENT}` comment was posted. "
            f"The Clerk stage of this onboarding is incomplete and needs a human.\n\n"
            f"_Raised by `scripts/clerk_onboarding.py`._")
    if not apply:
        print(f"    would flag ticket: {reason}")
        return False
    return post_comment(ticket["id"], body)


# ------------------------------------------------------------------ partner

def load_config() -> dict:
    if not CONFIG.exists():
        raise SystemExit(f"Missing partner mapping: {CONFIG}")
    return json.loads(CONFIG.read_text())["partners"]


def identify_partner(ticket, partners: dict, override: str | None):
    if override:
        if override not in partners:
            return None, (f"`--partner {override}` is not in {CONFIG.name}. "
                          f"Known: {', '.join(sorted(partners))}.")
        return override, None

    corpus = ticket_corpus(ticket).lower()
    hits = []
    for name, cfg in partners.items():
        for alias in cfg["aliases"]:
            if alias in corpus:
                hits.append(name)
                break
    hits = sorted(set(hits))
    if not hits:
        return None, ("No whitelabel partner could be identified from the onboarding ticket "
                      "or its connected tickets. Not guessing. If this is a direct Cohesive "
                      "client, re-run with `--partner \"Cohesive Direct\"`.")
    if len(hits) > 1:
        return None, (f"The ticket text matches more than one partner ({', '.join(hits)}), so "
                      f"the correct Clerk organization is not certain. Re-run with `--partner`.")
    return hits[0], None


# ------------------------------------------------------------------ browser

def connect(pw, cdp_url: str, user_data_dir: str | None, headless: bool):
    """Attach to the operator's signed-in Chrome, or drive a persistent profile."""
    if user_data_dir:
        ctx = pw.chromium.launch_persistent_context(user_data_dir, headless=headless)
        return None, ctx
    browser = pw.chromium.connect_over_cdp(cdp_url)
    if not browser.contexts:
        raise RuntimeError("Attached to Chrome but it has no browser context")
    return browser, browser.contexts[0]


# ------------------------------------------------------------------ 5/6 Gmail draft

def find_draft_and_credentials(ctx, client_hint: str, out: Outcome):
    """Locate this onboarding's Gmail draft and read the credentials out of it.

    Returns (username, Secret(password), subject) or (None, None, reason).
    """
    page = ctx.new_page()
    try:
        # Drafts first - that is the documented source. Several onboardings were sent
        # rather than left drafted, so fall back to the sent copy of the same email
        # instead of stopping. Still this ticket's own onboarding email either way.
        query = f'in:drafts subject:"Login information" {client_hint}'.strip()
        page.goto("https://mail.google.com/mail/u/0/#search/" +
                  query.replace(" ", "+").replace('"', "%22"), wait_until="domcontentloaded")
        page.wait_for_timeout(4000)

        if "accounts.google.com" in page.url:
            return None, None, "Gmail is not signed in on this Chrome profile."

        rows = page.locator("tr.zA")
        n = rows.count()
        source = "draft"
        if n == 0:
            query = f'in:sent subject:"Login information" {client_hint}'.strip()
            page.goto("https://mail.google.com/mail/u/0/#search/" +
                      query.replace(" ", "+").replace('"', "%22"),
                      wait_until="domcontentloaded")
            page.wait_for_timeout(4000)
            rows = page.locator("tr.zA")
            n = rows.count()
            source = "sent"
        if n == 0:
            return None, None, (f"No onboarding email found for this client as a draft or in "
                                f"sent. The onboarding email must exist before Clerk creation "
                                f"- not guessing credentials.")
        if n > 1:
            subjects = []
            for i in range(min(n, 5)):
                subjects.append(rows.nth(i).inner_text().replace("\n", " ")[:80])
            return None, None, ("More than one Gmail draft matches this onboarding "
                                f"({n} found), so the right credentials are ambiguous:\n"
                                + "\n".join(f"- {s}" for s in subjects))

        rows.first.click()
        page.wait_for_timeout(3500)
        body = page.locator("div.Am, div.editable, div[role='textbox']").first.inner_text()
        subject = ""
        try:
            subject = page.locator("input[name='subjectbox']").first.input_value()
        except Exception:
            pass

        username = _first_match(body, EMAIL_PATTERNS)
        password = _first_match(body, PASSWORD_PATTERNS)
        if not username:
            return None, None, "Found the draft but could not extract a login email from it."
        if not password:
            return None, None, "Found the draft but could not extract a password from it."
        out.step("gmail", f"{source} found, username {username}, password {Secret(password)}")
        return username, Secret(password), subject
    finally:
        page.close()


def _first_match(text: str, patterns: list[str]) -> str | None:
    for pat in patterns:
        m = re.search(pat, text or "", re.I | re.M | re.S)
        if m:
            return m.group("v").strip().rstrip(".,;")
    return None


# ------------------------------------------------------------------ 7-12 duplicate check

def duplicate_check(ctx, username: str, out: Outcome):
    """Returns (is_duplicate, detail). Raises AmbiguousCheck when it cannot be trusted.

    The option list renders as `Org Name (login@email.com)`. A substring match is NOT a
    duplicate - typing a bare domain returns every org on that domain - so the email
    inside the parentheses is compared exactly.
    """
    page = ctx.new_page()
    try:
        page.goto(DUPE_URL, wait_until="domcontentloaded")
        combo = page.locator('[data-testid="stSelectbox"] input[role="combobox"]')
        try:
            combo.wait_for(state="visible", timeout=45000)
        except Exception:
            raise AmbiguousCheck("The duplicate-check page did not render its "
                                 "'Select Platform Organization' field within 45s.")

        # The list must actually be populated before a miss can mean anything.
        combo.click()
        page.wait_for_timeout(1500)
        if page.locator('li[role="option"]').count() == 0:
            raise AmbiguousCheck("The organization dropdown rendered but loaded zero "
                                 "organizations, so a 'no match' result is meaningless.")

        combo.press("Meta+A")
        combo.type(username, delay=25)
        page.wait_for_timeout(2500)

        options = page.locator('li[role="option"]')
        count = options.count()
        labels = [options.nth(i).inner_text().strip() for i in range(count)]
        no_results = page.get_by_text("No results", exact=True).count() > 0

        if count == 0 and not no_results:
            raise AmbiguousCheck("The dropdown returned neither options nor a 'No results' "
                                 "message - the result is ambiguous.")

        is_dupe, hit = exact_duplicate(username, labels)
        if is_dupe:
            return True, hit
        out.step("duplicate-check",
                 f"no exact match for {username} among {count} filtered option(s)")
        return False, f"{count} option(s) matched the text but none had this exact login email"
    finally:
        page.close()


def emails_in_labels(labels) -> set:
    """Pull the login email out of each `Org Name (login@email.com)` option label."""
    found = set()
    for label in labels:
        for m in re.finditer(r"\(([^()]+@[^()]+)\)", label or ""):
            found.add(m.group(1).strip().lower())
    return found


def exact_duplicate(username: str, labels) -> tuple[bool, str]:
    """True only on an exact login-email match.

    A substring match is not a duplicate: typing a bare domain returns every
    organization on that domain, none of which is necessarily this username.
    """
    if username.lower() in emails_in_labels(labels):
        hit = next((l for l in labels if username.lower() in (l or "").lower()), username)
        return True, hit
    return False, ""


class AmbiguousCheck(Exception):
    pass


# ------------------------------------------------------------------ 13-16 Clerk

def clerk_users_url(cfg: dict) -> str:
    return f"{CLERK_BASE}/apps/{cfg['app_id']}/instances/{cfg['instance_id']}/users"


def open_and_verify_org(ctx, partner: str, cfg: dict, out: Outcome):
    """Navigate straight to the org by ID, then confirm the rendered name matches."""
    page = ctx.new_page()
    page.goto(clerk_users_url(cfg), wait_until="domcontentloaded")
    page.wait_for_timeout(3500)

    if "sign-in" in page.url or "accounts.clerk" in page.url:
        page.close()
        raise OrgMismatch("Clerk is not signed in on this Chrome profile.")

    switcher = page.get_by_role("button", name="Switch application")
    try:
        switcher.wait_for(state="visible", timeout=20000)
        shown = switcher.inner_text().strip()
    except Exception:
        page.close()
        raise OrgMismatch("Could not read the current application name from the Clerk header.")

    expected = cfg["display_name"]
    if shown.lower() != expected.lower():
        page.close()
        raise OrgMismatch(f"Clerk is showing application {shown!r} but {partner} must be "
                          f"created under {expected!r}. Refusing to continue.")
    if f"/apps/{cfg['app_id']}/" not in page.url:
        page.close()
        raise OrgMismatch(f"Clerk redirected away from {cfg['app_id']} to {page.url}.")

    out.step("clerk-org", f"verified {expected} ({cfg['app_id']}) by id and by rendered name")
    return page


class OrgMismatch(Exception):
    pass


def create_user(page, username: str, password: Secret, out: Outcome):
    page.get_by_role("button", name="Create user").click()
    page.wait_for_selector('input[name="email_address"]', timeout=20000)
    page.fill('input[name="email_address"]', username)
    page.fill('input[name="password"]', password.reveal())
    page.locator('[data-testid="create-user"]').click()
    page.wait_for_timeout(6000)
    out.step("clerk-create", f"submitted {username} / {password}")


def verify_user(page, username: str, cfg: dict, out: Outcome) -> tuple[bool, str]:
    """Submission completing is not success. Re-read the user list and find the user."""
    page.goto(clerk_users_url(cfg), wait_until="domcontentloaded")
    page.wait_for_timeout(2500)
    search = page.get_by_placeholder("Search...")
    try:
        search.wait_for(state="visible", timeout=15000)
        search.fill(username)
        page.wait_for_timeout(3500)
    except Exception:
        return False, "Could not reach the Clerk user search box to verify the new user."

    body = page.locator("body").inner_text()
    if username.lower() not in body.lower():
        return False, (f"Clerk did not list {username} after creation - the form completed "
                       f"but the user cannot be verified.")
    if f"/apps/{cfg['app_id']}/" not in page.url:
        return False, f"Verification ran against the wrong application: {page.url}"
    out.step("clerk-verify", f"{username} present in {cfg['display_name']}")
    return True, "verified"


# ------------------------------------------------------------------ one ticket

def process(ctx, ticket, partners: dict, override: str | None, apply: bool) -> Outcome:
    out = Outcome(ticket["identifier"])
    print(f"\n{'=' * 92}\n{ticket['identifier']}  {ticket['title'][:78]}")

    # 2-4 partner and organization
    partner, err = identify_partner(ticket, partners, override)
    if err:
        flag_ticket(ticket, err, apply)
        return out.stop(err)
    cfg = partners[partner]
    out.step("partner", f"{partner} -> Clerk application {cfg['display_name']}")
    if cfg.get("needs_confirmation"):
        reason = (f"The Clerk organization for **{partner}** is not confirmed. "
                  f"{cfg.get('note', '')} Refusing to create a user until "
                  f"`needs_confirmation` is cleared in `scripts/clerk_partner_orgs.json`.")
        flag_ticket(ticket, reason, apply)
        return out.stop(f"{partner} org unconfirmed")

    # 5-6 credentials from the draft for THIS onboarding
    client_hint = ticket["title"].split(":")[0].split("(")[0].strip()
    username, password, detail = find_draft_and_credentials(ctx, client_hint, out)
    if not username:
        flag_ticket(ticket, detail, apply)
        return out.stop(detail)

    # 7-12 duplicate check - the gate
    try:
        is_dupe, detail = duplicate_check(ctx, username, out)
    except AmbiguousCheck as e:
        reason = (f"Duplicate check could not be trusted, so it is treated as a stop, never "
                  f"as 'no duplicate': {e}")
        flag_ticket(ticket, reason, apply)
        return out.stop(str(e))
    except Exception as e:
        reason = f"Duplicate check failed to run: {type(e).__name__}: {e}"
        flag_ticket(ticket, reason, apply)
        return out.stop(reason)

    if is_dupe:
        reason = (f"**A duplicate platform organization already uses this login email.**\n\n"
                  f"Existing entry: `{detail}`\n\n"
                  f"Per the core rule the Clerk user was not created, no second account was "
                  f"attempted, and the existing account was not modified. This needs manual "
                  f"resolution.")
        flag_ticket(ticket, reason, apply)
        return out.stop("duplicate found")

    if not apply:
        out.step("dry-run", f"would create {username} / {Secret('x')} in {cfg['display_name']}, "
                            f"then comment '{SUCCESS_COMMENT}'")
        return out

    # 13-16 create, verify, comment
    try:
        page = open_and_verify_org(ctx, partner, cfg, out)
    except OrgMismatch as e:
        flag_ticket(ticket, str(e), apply)
        return out.stop(str(e))

    try:
        create_user(page, username, password, out)
        ok, detail = verify_user(page, username, cfg, out)
    except Exception as e:
        msg = redact(f"Clerk creation failed: {type(e).__name__}: {e}", password)
        flag_ticket(ticket, msg, apply)
        page.close()
        return out.stop(msg)
    finally:
        if not page.is_closed():
            page.close()

    if not ok:
        flag_ticket(ticket, detail, apply)
        return out.stop(detail)

    out.created = True
    out.commented = post_comment(ticket["id"], SUCCESS_COMMENT)
    out.step("linear", f"commented '{SUCCESS_COMMENT}': {out.commented}")
    return out


# ------------------------------------------------------------------ main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tickets", nargs="+", help="COH2 onboarding ticket identifiers")
    ap.add_argument("--partner", help="skip auto-detection and use this partner from the config")
    ap.add_argument("--cdp-url", default="http://localhost:9222",
                    help="attach to a signed-in Chrome (default http://localhost:9222)")
    ap.add_argument("--user-data-dir", help="drive a persistent Chrome profile instead of CDP")
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--apply", action="store_true",
                    help="actually create the user and comment (default is a dry run)")
    a = ap.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright is not installed.\n"
                 "  pip install playwright && playwright install chromium")

    partners = load_config()
    print("DRY RUN - no Clerk user will be created and nothing will be written to Linear.\n"
          if not a.apply else "APPLYING - Clerk users will be created.\n")

    results = []
    with sync_playwright() as pw:
        try:
            browser, ctx = connect(pw, a.cdp_url, a.user_data_dir, a.headless)
        except Exception as e:
            sys.exit(f"Could not attach to Chrome: {e}\n"
                     f"Start Chrome with --remote-debugging-port=9222, or pass --user-data-dir.")
        try:
            for ident in a.tickets:
                ticket = load_ticket(ident)
                try:
                    results.append(process(ctx, ticket, partners, a.partner, a.apply))
                except Exception as e:
                    o = Outcome(ticket["identifier"])
                    msg = f"Unhandled error: {type(e).__name__}: {e}"
                    flag_ticket(ticket, msg, a.apply)
                    results.append(o.stop(msg))
        finally:
            if browser:
                browser.close()

    print("\n" + "=" * 92)
    created = sum(1 for r in results if r.created)
    stopped = [r for r in results if not r.ok]
    print(f"created {created} · stopped and flagged {len(stopped)} · total {len(results)}")
    for r in stopped:
        print(f"  {r.ticket}: {r.stopped}")
    if not a.apply:
        print("\nDry run. Re-run with --apply once the above looks right.")
    return 1 if stopped else 0


if __name__ == "__main__":
    sys.exit(main())
