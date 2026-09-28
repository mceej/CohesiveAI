#!/usr/bin/env python3
"""Mechanical checks for the onboarding procedure in ONBOARDING.md.

Campaign checks (ONBOARDING.md sections 2 and 3):
  mailbox provenance - every attached mailbox sits on a domain from the client's
                       connected `Purchase mailboxes ...` ticket, and one persona only
  sending schedule   - Sunday-Thursday, 07:00-21:00, client's local timezone.
                       Smartlead days are 0=Sunday ... 6=Saturday, so Sun-Thu is [0,1,2,3,4]

Comment check (ONBOARDING.md section 12):
  the verticals/geolocation comment must carry no numbers, no parentheses,
  no numbered formatting, and no campaign numbers or names

Usage
  check_onboarding_standard.py 3995000 3995001
  check_onboarding_standard.py 3995000 --domains retnservices.co,thetnservices.co
  check_onboarding_standard.py 3995000 --fix-schedule
  check_onboarding_standard.py 3995000 --tz America/Chicago --fix-schedule
  check_onboarding_standard.py --comment-check draft_verticals_geo.md

Exit code is 1 if anything fails, so it can gate a CI step or a hook.
"""
import argparse, json, re, subprocess, sys, time
from pathlib import Path

WANT_DAYS = [0, 1, 2, 3, 4]          # Sunday-Thursday
WANT_START, WANT_END = "07:00", "21:00"
API = "https://server.smartlead.ai/api/v1"
UA = "Mozilla/5.0"
KEY_NOTE = Path(__file__).resolve().parent.parent / "memory" / "reference_smartlead_public_api_key.md"


def api_key() -> str:
    """Read the key at call time from the memory note. Never hardcode or print it.

    The note stores it split across two lines - a stable prefix and a rotating suffix -
    so assemble them. Falls back to a full inline key if the note format ever changes.
    """
    note = KEY_NOTE.read_text()
    pre = re.search(r"Stable prefix:\s*`([^`]+)`", note)
    suf = re.search(r"Suffix as of [^:]*:\s*`([^`]+)`", note)
    if pre and suf:
        head, tail = pre.group(1).strip(), suf.group(1).strip()
        return head + tail if head.endswith("_") else f"{head}_{tail}"
    whole = re.search(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}_[A-Za-z0-9]+", note)
    if whole:
        return whole.group(0)
    sys.exit(f"No Smartlead key found in {KEY_NOTE} - ask the operator whether it rotated")


def req(method, path, key, body=None, timeout=70):
    url = f"{API}{path}{'&' if '?' in path else '?'}api_key={key}"
    args = ["curl", "-sS", "-A", UA, "--max-time", str(timeout)]
    if method != "GET":
        args += ["-X", method, "-H", "Content-Type: application/json", "-d", json.dumps(body or {})]
    args.append(url)
    for attempt in range(5):
        out = subprocess.run(args, capture_output=True, text=True).stdout
        try:
            return json.loads(out)
        except Exception:
            time.sleep(1 + attempt)
    return None


def check_schedule(camp):
    cron = camp.get("scheduler_cron_value") or {}
    days = sorted(cron.get("days") or [])
    problems = []
    if days != WANT_DAYS:
        label = "Mon-Fri" if days == [1, 2, 3, 4, 5] else str(days)
        problems.append(f"days {label} — want Sun-Thu {WANT_DAYS}")
    if cron.get("startHour") != WANT_START or cron.get("endHour") != WANT_END:
        problems.append(f"window {cron.get('startHour')}-{cron.get('endHour')} "
                        f"— want {WANT_START}-{WANT_END}")
    if not cron.get("tz"):
        problems.append("timezone unset — must be the client's local zone")
    return cron, problems


def check_mailboxes(boxes, allowed):
    domains, personas, stray = {}, set(), []
    for b in boxes:
        email = (b.get("from_email") or "").lower()
        dom = email.split("@")[-1] if "@" in email else "?"
        domains[dom] = domains.get(dom, 0) + 1
        personas.add(b.get("from_name"))
        if allowed and dom not in allowed:
            stray.append(email)
    problems = []
    if allowed:
        if stray:
            problems.append(f"{len(stray)} mailbox(es) outside the purchase ticket's domains: "
                            + ", ".join(sorted(stray)[:6]) + ("…" if len(stray) > 6 else ""))
        missing = sorted(allowed - set(domains))
        if missing:
            problems.append("purchased domains not attached: " + ", ".join(missing))
    if len(personas) > 1:
        problems.append("more than one sender persona on the campaign: "
                        + ", ".join(sorted(str(p) for p in personas)))
    return domains, personas, problems


def check_comment(path):
    """Validate a drafted verticals/geolocation comment against ONBOARDING.md section 12."""
    text = Path(path).read_text()
    problems = []

    digits = sorted(set(re.findall(r"\d", text)))
    if digits:
        sample = re.findall(r"\S*\d[\S]*", text)[:6]
        problems.append("contains numbers - the comment must carry none: "
                        + ", ".join(sample) + ("..." if len(sample) == 6 else ""))
    if "(" in text or ")" in text:
        problems.append(f"contains parentheses ({text.count('(') + text.count(')')} of them)")
    numbered = [ln.strip() for ln in text.splitlines() if re.match(r"\s*\(?\d+[.)]\s", ln)]
    if numbered:
        problems.append("uses numbered formatting: " + numbered[0][:60])
    for word in ("campaign id", "campaign number", "campaign name"):
        if word in text.lower():
            problems.append(f"mentions {word!r} - campaign identity belongs in the other comment")

    print(f"\ncomment check: {path}")
    print(f"  {len(text.splitlines())} lines, {len(text)} chars")
    for p in problems:
        print(f"  \u2717 {p}")
    if not problems:
        print("  \u2713 no numbers, no parentheses, no numbered formatting, no campaign identity")
    return bool(problems)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("campaigns", nargs="*", type=int)
    ap.add_argument("--comment-check", metavar="FILE",
                    help="validate a drafted verticals/geolocation comment (ONBOARDING.md \u00a7 12)")
    ap.add_argument("--domains", help="comma-separated allowed domains from the purchase ticket")
    ap.add_argument("--tz", help="timezone to write with --fix-schedule (default: keep existing)")
    ap.add_argument("--fix-schedule", action="store_true",
                    help="write the Sun-Thu 07:00-21:00 window, then verify by re-reading")
    a = ap.parse_args()

    if not a.campaigns and not a.comment_check:
        ap.error("give at least one campaign id, or --comment-check FILE")

    failed_comment = check_comment(a.comment_check) if a.comment_check else False
    if not a.campaigns:
        print("\nFAIL - see \u2717 lines above" if failed_comment else "\nComment passes section 12")
        return 1 if failed_comment else 0

    key = api_key()
    allowed = {d.strip().lower() for d in a.domains.split(",")} if a.domains else set()
    failed = False

    for cid in a.campaigns:
        camp = req("GET", f"/campaigns/{cid}", key) or {}
        boxes = req("GET", f"/campaigns/{cid}/email-accounts", key) or []
        if not isinstance(boxes, list):
            boxes = []
        name = (camp.get("name") or "?")[:58]
        print(f"\n{cid}  {name}  [{camp.get('status')}]")

        cron, sched_problems = check_schedule(camp)
        print(f"  schedule : tz={cron.get('tz')} days={sorted(cron.get('days') or [])} "
              f"{cron.get('startHour')}-{cron.get('endHour')}")
        domains, personas, box_problems = check_mailboxes(boxes, allowed)
        healthy = sum(1 for b in boxes if b.get("is_smtp_success") and b.get("is_imap_success"))
        print(f"  mailboxes: {len(boxes)} attached, {healthy} connecting, "
              f"personas={sorted(str(p) for p in personas)}")
        print(f"             domains={', '.join(sorted(domains))}")

        if a.fix_schedule and sched_problems:
            tz = a.tz or cron.get("tz")
            if not tz:
                print("  ✗ cannot fix: no timezone known — pass --tz")
                failed = True
            else:
                body = {"timezone": tz, "days_of_the_week": WANT_DAYS,
                        "start_hour": WANT_START, "end_hour": WANT_END,
                        "min_time_btw_emails": camp.get("min_time_btwn_emails") or 40,
                        "max_new_leads_per_day": camp.get("max_leads_per_day") or 300}
                if camp.get("schedule_start_time"):
                    body["schedule_start_time"] = camp["schedule_start_time"]
                resp = req("POST", f"/campaigns/{cid}/schedule", key, body)
                time.sleep(3)
                again = req("GET", f"/campaigns/{cid}", key) or {}
                cron, sched_problems = check_schedule(again)
                ok = not sched_problems
                print(f"  → POST /schedule {json.dumps(resp)[:90]}")
                print(f"  → now tz={cron.get('tz')} days={sorted(cron.get('days') or [])} "
                      f"{cron.get('startHour')}-{cron.get('endHour')} | compliant: {ok}")

        for p in sched_problems:
            print(f"  ✗ schedule: {p}")
        for p in box_problems:
            print(f"  ✗ mailboxes: {p}")
        if not sched_problems and not box_problems:
            print("  ✓ both rules pass")
        failed |= bool(sched_problems or box_problems)

    failed |= failed_comment
    print("\nFAIL - see \u2717 lines above" if failed else "\nAll checks pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
