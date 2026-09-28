#!/usr/bin/env python3
"""Split the billing/Stripe part of a ticket out to Marj as its own Linear issue.

When a ticket I'm handling turns out to involve billing or Stripe, that part is not mine
to action - it goes to Marj (marjorie@cohesiveapp.com), who coordinates billing with
Kevin and owns the Stripe Action Tracker. See COH2-177920: "This is about billing, so please
assign it to Marj because she's already coordinating with Kevin."

This script finds the billing signal, then creates one COH2 issue per source ticket,
assigned to Marj, related to the source, and leaves a pointer comment on the source so
the trail runs both ways.

Dry run by default - nothing is written until you pass --apply.

Usage
  billing_escalation.py COH2-176908 COH2-175529          # dry run, explicit tickets
  billing_escalation.py --scan-assignee john --days 14   # dry run, sweep recent tickets
  billing_escalation.py COH2-176908 --apply              # create it
  billing_escalation.py COH2-176908 --apply --due 2026-10-02
  billing_escalation.py --scan-assignee john --state Todo --apply

Writes authenticate with LINEAR_API_KEY, which is the john account - hard rule 6.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time

TEAM_KEY = "COH2"
MARJ_EMAIL = "marjorie@cohesiveapp.com"
GRAPHQL = "https://api.linear.app/graphql"

# What John asked for: trigger on 'billing' or 'stripe'. Nothing else fires on its own.
TRIGGER_TERMS = ["billing", "stripe"]

# Not triggers. Reported as context so the new ticket carries the actual ask.
SUPPORTING_TERMS = [
    "stripe tracker", "chargeback", "refund", "credit", "invoice", "subscription",
    "overcharge", "double charge", "charged", "payment", "card declined", "proration",
    "pause billing", "resume billing", "cancel", "receipt",
]

# Literal boilerplate that mentions Stripe without asking for anything. The standard
# onboarding email carries a Stripe payment link, so it turns up in every forwarded
# onboarding thread - a link is not a billing request.
IGNORE_PHRASES = [
    "stripe payment link for set up fee",
    "stripe payment link",
    "subscription starts 2 weeks later",
]

# A trigger term only counts as a real billing ask when it sits near one of these, or
# when it appears in the ticket title. Keeps "here is your Stripe link" out of Marj's queue.
ACTION_WORDS = [
    "refund", "refunded", "credit", "credited", "chargeback", "charge", "charged",
    "charging", "overcharge", "double charge", "invoice", "invoiced", "dispute",
    "disputed", "tracker", "billed", "not be charged", "hold billing", "pause billing",
    "resume billing", "next billing", "proration", "prorate", "receipt", "subscription",
]
# Deliberately left out: "rate" and "price" - this workspace says "reply rate" and
# "bounce rate" constantly, so they would mark almost every ticket high.
ACTION_WINDOW = 220   # characters either side of the trigger

# Automation boilerplate - matching inside these is noise, not a billing signal.
BOILERPLATE = [
    r"^\*\*Re-dated",
    r"^\*\*Correction — close-out date fixed",
    r"^This comment thread is synced to",
    r"^\*\*Closed —",
]

MARKER = "billing-escalation"


# ---------------------------------------------------------------- Linear plumbing

def gql(query, variables=None, tries=4):
    key = os.environ.get("LINEAR_API_KEY")
    if not key:
        sys.exit("LINEAR_API_KEY is not set - writes must go through the john account (hard rule 6)")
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
            sys.exit("Linear API error: " + json.dumps(data["errors"])[:500])
        return data
    sys.exit("Linear API unreachable after retries")


ISSUE_FIELDS = """
 id identifier title description url dueDate createdAt updatedAt
 state { name type } assignee { displayName email }
 labels { nodes { name } }
 comments(first: 50) { nodes { createdAt user { displayName } body } }
 relations { nodes { type relatedIssue { identifier title description state { name type } } } }
 inverseRelations { nodes { type issue { identifier title description state { name type } } } }
"""


def fetch_by_identifier(idents):
    numbers = []
    for raw in idents:
        m = re.search(r"(\d+)\s*$", raw.strip())
        if not m:
            sys.exit(f"Cannot read a ticket number out of {raw!r}")
        numbers.append(int(m.group(1)))
    q = "query($f: IssueFilter) { issues(filter: $f, first: 250) { nodes { %s } } }" % ISSUE_FIELDS
    data = gql(q, {"f": {"number": {"in": numbers}, "team": {"key": {"eq": TEAM_KEY}}}})
    found = data["data"]["issues"]["nodes"]
    got = {int(n["identifier"].split("-")[1]) for n in found}
    for missing in sorted(set(numbers) - got):
        print(f"  ! {TEAM_KEY}-{missing} not found in team {TEAM_KEY}", file=sys.stderr)
    return found


def fetch_by_scan(assignee, days, state=None):
    since = (dt.datetime.now(dt.UTC) - dt.timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    f = {"team": {"key": {"eq": TEAM_KEY}}, "updatedAt": {"gte": since}}
    if assignee:
        # accept a display name or an email
        key = "email" if "@" in assignee else "displayName"
        f["assignee"] = {key: {"eqIgnoreCase": assignee}}
    if state:
        f["state"] = {"name": {"eqIgnoreCase": state}}
    q = ("query($f: IssueFilter, $a: String) { issues(filter: $f, first: 200, after: $a) { "
         "pageInfo { hasNextPage endCursor } nodes { %s } } }" % ISSUE_FIELDS)
    out, cursor = [], None
    while True:
        page = gql(q, {"f": f, "a": cursor})["data"]["issues"]
        out += page["nodes"]
        if not page["pageInfo"]["hasNextPage"]:
            return out
        cursor = page["pageInfo"]["endCursor"]


def resolve_marj():
    data = gql("{ users(first: 250) { nodes { id name displayName email active } } }")
    for u in data["data"]["users"]["nodes"]:
        if (u["email"] or "").lower() == MARJ_EMAIL:
            if not u["active"]:
                sys.exit(f"{MARJ_EMAIL} exists but is deactivated in Linear - stopping rather than guessing")
            return u
    sys.exit(f"No Linear user with email {MARJ_EMAIL} - stopping rather than assigning to someone else")


def team_id():
    data = gql('{ teams(filter: {key: {eq: "%s"}}) { nodes { id key } } }' % TEAM_KEY)
    nodes = data["data"]["teams"]["nodes"]
    if not nodes:
        sys.exit(f"Team {TEAM_KEY} not found")
    return nodes[0]["id"]


# ---------------------------------------------------------------- detection

def is_boilerplate(body):
    head = (body or "").strip()
    return any(re.search(p, head, re.M) for p in BOILERPLATE)


def find_terms(text, terms):
    """Return the terms present, word-boundary and case-insensitive."""
    hits = []
    low = (text or "").lower()
    for t in terms:
        if re.search(r"\b" + re.escape(t) + r"\b", low):
            hits.append(t)
    return hits


URL_RE = re.compile(r"https?://\S+|\b[\w.-]+\.(?:com|co|org|net|io|ca|ai)\b/?\S*", re.I)


def scrub(text):
    """Blank boilerplate phrases and URLs so neither can trigger anything.

    A link to buy.stripe.com is a payment link, not somebody asking about a charge.
    Real billing asks always carry the ask in prose alongside it.
    """
    out = text or ""
    for phrase in IGNORE_PHRASES:
        out = re.sub(re.escape(phrase), " " * len(phrase), out, flags=re.I)
    return URL_RE.sub(lambda m: " " * len(m.group(0)), out)


def has_action_nearby(text, term):
    """Is there a billing-action word within ACTION_WINDOW characters of this term?"""
    flat = re.sub(r"\s+", " ", text or "")
    for m in re.finditer(r"\b" + re.escape(term) + r"\b", flat, re.I):
        lo = max(0, m.start() - ACTION_WINDOW)
        hi = min(len(flat), m.end() + ACTION_WINDOW)
        window = flat[lo:hi].lower()
        for w in ACTION_WORDS:
            if re.search(r"\b" + re.escape(w) + r"\b", window):
                return w
    return None


def excerpt(text, term, width=150):
    """One readable line of context around the first occurrence of term."""
    flat = re.sub(r"\s+", " ", text or "")
    m = re.search(r"\b" + re.escape(term) + r"\b", flat, re.I)
    if not m:
        return ""
    start = max(0, m.start() - width // 2)
    end = min(len(flat), m.end() + width // 2)
    return ("…" if start else "") + flat[start:end].strip() + ("…" if end < len(flat) else "")


def inspect(issue):
    """Where did billing/stripe show up, and what is the surrounding ask?"""
    sources = []   # (where, text)
    sources.append(("title", issue["title"] or ""))
    sources.append(("description", issue["description"] or ""))
    for c in issue["comments"]["nodes"]:
        if is_boilerplate(c["body"]):
            continue
        who = (c["user"] or {}).get("displayName", "?")
        sources.append((f"comment {c['createdAt'][:10]} {who}", c["body"] or ""))

    triggers, supporting, evidence = [], [], []
    tier = None
    for where, raw in sources:
        text = scrub(raw)
        for h in find_terms(text, TRIGGER_TERMS):
            if h not in triggers:
                triggers.append(h)
            near = has_action_nearby(text, h)
            if where == "title":
                why, this_tier = "in the title", "high"
            elif near:
                why, this_tier = f"near '{near}'", "high"
            else:
                why, this_tier = "mentioned only, no billing action nearby", "low"
            if this_tier == "high":
                tier = "high"
            elif tier is None:
                tier = "low"
            evidence.append((where, h, excerpt(text, h), why, this_tier))
    whole = scrub("\n".join(t for _, t in sources))
    for t in SUPPORTING_TERMS:
        if find_terms(whole, [t]):
            supporting.append(t)
    return triggers, supporting, evidence, tier


def already_escalated(issue):
    """True if a billing issue for this source already exists, via relation + marker."""
    src = issue["identifier"]
    rel = [r["relatedIssue"] for r in issue["relations"]["nodes"]]
    rel += [r["issue"] for r in issue["inverseRelations"]["nodes"]]
    for other in rel:
        desc = other.get("description") or ""
        if f"{MARKER} source={src}" in desc:
            return other
    return None


# ---------------------------------------------------------------- ticket building

def client_of(title):
    """House titles read 'Client (Contact): action by date'. Take the part before the colon."""
    head = (title or "").split(":")[0].strip()
    return head or "Unknown client"


def next_business_day(days_out):
    d = dt.date.today()
    added = 0
    while added < days_out:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:          # Mon-Fri; a Saturday due date has been wrong before
            added += 1
    return d.isoformat()


def build(issue, triggers, supporting, evidence, due):
    src = issue["identifier"]
    client = client_of(issue["title"])
    terms = " / ".join(triggers)
    title = f"{client}: {terms.title()} item raised on {src} - review and action with Kevin by {due}"

    lines = []
    lines.append(f"<!-- {MARKER} source={src} -->")
    lines.append("")
    lines.append(f"Split out of [{src}]({issue['url']}) because it involves "
                 f"**{terms}**, which sits with Marj rather than with whoever is working the source ticket.")
    lines.append("")
    lines.append(f"**Source ticket:** [{src}]({issue['url']}) — {issue['title']}")
    owner = (issue["assignee"] or {}).get("displayName") or "unassigned"
    lines.append(f"**Currently with:** {owner} · state {issue['state']['name']}"
                 + (f" · due {issue['dueDate']}" if issue["dueDate"] else ""))
    lines.append("")
    lines.append("**Where the billing signal is**")
    lines.append("")
    seen = set()
    for where, term, ex, why, etier in evidence:
        key = (where, term)
        if key in seen:
            continue
        seen.add(key)
        tag = "" if etier == "high" else " _(weak signal)_"
        lines.append(f"- *{where}* — `{term}` {why}{tag}: {ex}" if ex
                     else f"- *{where}* — `{term}` {why}{tag}")
    lines.append("")
    if supporting:
        lines.append("**Also mentioned:** " + ", ".join(f"`{s}`" for s in supporting))
        lines.append("")
    lines.append("**What this ticket is for**")
    lines.append("")
    lines.append("Take the billing side of the source ticket: confirm what Stripe actually shows, "
                 "record the outcome in the **Stripe Action Tracker**, and say here what was decided "
                 "so the source ticket can close. If money moves — a credit, a refund, a rate change, "
                 "a pause that must not be charged — the tracker row is the record of it.")
    lines.append("")
    lines.append("Worth putting the tracker row in a comment here when it exists, the way "
                 "[COH2-176908](https://linear.app/cohesiveapp/issue/COH2-176908) did — row number, "
                 "customer id, action, reason, whether Stripe was updated, and whether the client was "
                 "told. On that ticket Stripe had been updated and the tracker said the client was "
                 "informed, but the only message the client had actually received was "
                 "*\"forwarded to our billing team\"* — so the two questions are worth answering "
                 "separately.")
    lines.append("")
    lines.append("No client-facing email goes out from this ticket without John's go-ahead.")
    lines.append("")
    lines.append(f"_Raised automatically from {src} by `scripts/billing_escalation.py`._")
    return title, "\n".join(lines)


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tickets", nargs="*", help="COH2 identifiers, e.g. COH2-176908 (or bare numbers)")
    ap.add_argument("--scan-assignee", metavar="WHO",
                    help="instead of explicit tickets, sweep recent tickets for this assignee "
                         "(display name or email)")
    ap.add_argument("--days", type=int, default=14, help="scan window in days (default 14)")
    ap.add_argument("--state", help="restrict a scan to one workflow state, e.g. Todo")
    ap.add_argument("--due", help="due date for the new ticket, YYYY-MM-DD "
                                  "(default: the source ticket's due date, else 2 business days out)")
    ap.add_argument("--due-days", type=int, default=2,
                    help="business days out when the source has no due date (default 2)")
    ap.add_argument("--no-source-comment", action="store_true",
                    help="skip the pointer comment on the source ticket")
    ap.add_argument("--include-low", action="store_true",
                    help="also escalate weak signals - a bare 'stripe'/'billing' mention with no "
                         "billing action near it (default: report them, don't escalate)")
    ap.add_argument("--force", action="store_true",
                    help="create even if this source already has a billing ticket")
    ap.add_argument("--apply", action="store_true",
                    help="actually write to Linear (default is a dry run)")
    a = ap.parse_args()

    if not a.tickets and not a.scan_assignee:
        ap.error("give ticket identifiers, or --scan-assignee WHO")

    issues = fetch_by_identifier(a.tickets) if a.tickets else \
        fetch_by_scan(a.scan_assignee, a.days, a.state)
    if not issues:
        print("No tickets matched.")
        return 0
    issues.sort(key=lambda n: -int(n["identifier"].split("-")[1]))

    marj = resolve_marj()
    tid = team_id() if a.apply else None

    print(f"Assignee for new tickets: {marj['displayName']} <{marj['email']}>")
    print(f"Scanned {len(issues)} ticket(s) · trigger terms: {', '.join(TRIGGER_TERMS)}")
    print("DRY RUN - nothing will be written. Re-run with --apply to create.\n"
          if not a.apply else "APPLYING - creating tickets in Linear.\n")

    created, skipped, clean, low = 0, 0, 0, []
    for issue in issues:
        triggers, supporting, evidence, tier = inspect(issue)
        if not triggers:
            clean += 1
            continue
        if tier == "low" and not a.include_low:
            low.append((issue["identifier"], issue["title"], triggers))
            continue

        src = issue["identifier"]
        print("=" * 96)
        print(f"{src}  {issue['title'][:80]}")
        print(f"  triggers: {', '.join(triggers)}"
              + (f"  ·  also: {', '.join(supporting[:6])}" if supporting else ""))

        existing = already_escalated(issue)
        if existing and not a.force:
            state = existing["state"]["name"]
            print(f"  SKIP - already escalated as {existing['identifier']} [{state}]. "
                  f"Use --force to add another.")
            skipped += 1
            continue

        due = a.due or issue["dueDate"] or next_business_day(a.due_days)
        title, body = build(issue, triggers, supporting, evidence, due)

        print(f"  NEW TICKET")
        print(f"    title : {title}")
        print(f"    assign: {marj['displayName']}")
        print(f"    due   : {due}")
        print(f"    team  : {TEAM_KEY}")
        for line in body.splitlines():
            if line.startswith("- *") or line.startswith("**Where"):
                print(f"    | {line}")

        if not a.apply:
            created += 1
            continue

        res = gql("""mutation($i: IssueCreateInput!) {
          issueCreate(input: $i) { success issue { id identifier url } } }""",
                  {"i": {"teamId": tid, "title": title, "description": body,
                         "assigneeId": marj["id"], "dueDate": due}})
        node = res["data"]["issueCreate"]
        if not node["success"]:
            print("    ! issueCreate returned success=false")
            continue
        new = node["issue"]

        rel = gql("""mutation($a: String!, $b: String!) {
          issueRelationCreate(input: {issueId: $a, relatedIssueId: $b, type: related}) { success } }""",
                  {"a": new["id"], "b": issue["id"]})
        rel_ok = rel["data"]["issueRelationCreate"]["success"]

        cmt_ok = None
        if not a.no_source_comment:
            note = (f"**Billing split out to Marj — [{new['identifier']}]({new['url']}).**\n\n"
                    f"This ticket mentions {', '.join('`' + t + '`' for t in triggers)}, and the billing "
                    f"side of it sits with Marj rather than here. She'll confirm what Stripe shows and "
                    f"write the outcome into the Stripe Action Tracker.\n\n"
                    f"Nothing else on this ticket changes — it stays with "
                    f"{(issue['assignee'] or {}).get('displayName') or 'whoever picks it up'}.")
            c = gql("""mutation($i: String!, $b: String!) {
              commentCreate(input: {issueId: $i, body: $b}) { success } }""",
                    {"i": issue["id"], "b": note})
            cmt_ok = c["data"]["commentCreate"]["success"]

        # hard rule 4 - verify by re-reading live
        back = gql("query($f: IssueFilter) { issues(filter: $f, first: 5) { nodes { "
                   "identifier assignee { email } dueDate state { name } "
                   "relations { nodes { relatedIssue { identifier } } } } } }",
                   {"f": {"number": {"eq": int(new["identifier"].split("-")[1])},
                          "team": {"key": {"eq": TEAM_KEY}}}})
        v = back["data"]["issues"]["nodes"][0]
        linked = [r["relatedIssue"]["identifier"] for r in v["relations"]["nodes"]]
        ok = (v["assignee"] or {}).get("email", "").lower() == MARJ_EMAIL and src in linked
        print(f"    -> created {new['identifier']}  {new['url']}")
        print(f"    -> verified live: assignee {(v['assignee'] or {}).get('email')} · due {v['dueDate']} "
              f"· related {linked} · source comment {cmt_ok} · relation {rel_ok}")
        print(f"    -> {'OK' if ok else 'CHECK THIS - assignee or relation did not land'}")
        created += 1

    print("=" * 96)
    verb = "would create" if not a.apply else "created"
    print(f"{verb} {created} · skipped {skipped} already escalated · "
          f"held back {len(low)} weak signal(s) · {clean} with no billing or stripe mention")
    if low:
        print("\nWeak signals - 'billing'/'stripe' appears but no billing action sits near it.")
        print("Not escalated. Pass --include-low if you want them anyway.")
        for ident, title, trg in low[:20]:
            print(f"  {ident:<12} [{', '.join(trg)}] {title[:74]}")
        if len(low) > 20:
            print(f"  … and {len(low) - 20} more")
    if not a.apply and created:
        print("\nRe-run with --apply to create them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
