#!/usr/bin/env python3
"""Create the Smartlead campaign + sequences for Orfila Vineyard & Winery —
events/venue outreach to San Diego County businesses (Linear COH2-170724).

Sender persona: Allison Guetschow (Allison from Orfila). Per Kevin's
deliverability note on the ticket, email 1 carries NO phone/links (to land in
the inbox); the Events Team phone/email is delivered in the same-thread bumps
(steps 2 & 4). Flat spintax only; emailType conditional greeting on every step.

Run:  python3 build_orfila_campaign.py            # validate only
      python3 build_orfila_campaign.py --deploy   # validate + create (DRAFTED)
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"
CAMPAIGN_NAME = "Orfila - Events/Venue (San Diego County)"

GREET_DASH = ("{{#if emailType '==' \"personal\"}}"
              "{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{first_name}}"
              "{{else}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{/if}}")
GREET_COMMA = ("{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}}"
               "{{else}}{Hi|Hello|Hey}{{/if}},")
BR = "<div><br></div>"
SIG = ("<div>{Best|Cheers|Warmly},&nbsp;</div>"
       "<div>%sender-firstname%</div>"
       "<div><br></div>"
       "<div>Orfila Vineyard &amp; Winery</div>")

def D(s):
    return "<div>" + s + "</div>"

# ---------- shared step 1 lines (host + CTA) ----------
S1_L2 = D("We host {company parties|team celebrations|holiday gatherings|private receptions} "
          "and other get-togethers out on the grounds.")
S1_L3 = D("Do you have {anything coming up|a celebration on the calendar|an event in the works} "
          "you'd want a space for?")

def s1(opener):
    return D(GREET_DASH + "- " + opener) + BR + S1_L2 + BR + S1_L3 + BR + SIG

S1A = s1("I'm %sender-firstname% with Orfila Vineyard &amp; Winery, an event space up in North County San Diego.")
S1B = s1("I'm with Orfila Vineyard &amp; Winery - we're an event venue and winery in North County San Diego.")
S1C = s1("I'm %sender-firstname% over at Orfila Vineyard &amp; Winery, a winery and event space in North County.")
S1D = s1("found your business while looking through {{#if informalIndustry}}{{informalIndustry}} businesses"
         "{{else}}businesses{{/if}} around {{#if informalAddress}}{{informalAddress}}{{else}}San Diego{{/if}} - "
         "I'm with Orfila Vineyard &amp; Winery, an event space in North County.")

# ---------- step 2 bumps (deliver Events Team contact, per Kevin's note) ----------
S2A = (D(GREET_COMMA) + BR
       + D("{Forgot to add|Should have mentioned|One quick add} - you can reach our Events Team "
           "directly at 760.738.6501 or events@orfila.com to start planning.")
       + BR
       + D("Happy to {hold a date|put together a few options|walk you through the spaces} "
           "whenever the timing's right.")
       + BR + SIG)
S2B = (D(GREET_COMMA) + BR
       + D("Meant to include this - our Events Team is at 760.738.6501 or events@orfila.com "
           "if you'd like to start planning.")
       + BR
       + D("We can {host groups of all sizes|do indoor or outdoor|set up anything from a dinner "
           "to a full reception} - just say the word.")
       + BR + SIG)
S2C = (D(GREET_COMMA) + BR
       + D("Wanted to pass along our Events Team's direct line - 760.738.6501 or events@orfila.com.")
       + BR
       + D("If a {celebration|company event|gathering} is in the works, we'd love to "
           "{host it|put together options|hold a date for you}.")
       + BR + SIG)

# ---------- step 3 reframe (shared body, distinct subjects) ----------
S3 = (D(GREET_DASH + "-") + BR
      + D("{Whether it's a holiday party|Whether it's a company milestone|If you've got a team "
          "celebration|If there's a client event} coming up, we've got the space - "
          "{indoor and outdoor|room for any group size|a relaxed setting with vineyard views}.")
      + BR
      + D("Want me to {send over a few of our spaces|share some open dates|put together a couple options}?")
      + BR + SIG)

# ---------- step 4 closer bump ----------
S4 = (D(GREET_COMMA) + BR
      + D("{If a celebration is anywhere on the horizon|Whenever something comes up|If an event is "
          "even maybe in the works}, our Events Team can {walk you through the spaces|hold a date|"
          "put together options} - 760.738.6501 or events@orfila.com.")
      + BR
      + D("{No rush at all|Whenever the timing's right} - just reply and we'll take it from there.")
      + BR + SIG)

# ---------- subjects ----------
S1A_SUBJ = "{celebrations coming up|your next get-together|north county events|anything coming up}"
S1B_SUBJ = "{event space up north|north county venue|space for your team|{{informalAddress}} celebrations}"
S1C_SUBJ = "{your next celebration|team get-together|celebrations|holiday party space}"
S1D_SUBJ = "{events in {{informalAddress}}|{{informalIndustry}} celebrations|your spot in {{informalAddress}}|north county events}"
S3A_SUBJ = "{your next event|holiday party space|celebrations|team celebration}"
S3B_SUBJ = "{event space in north county|{{informalAddress}} venue|space for groups|north county events}"
S3C_SUBJ = "{your next get-together|celebrations coming up|event space|party space}"
S3D_SUBJ = "{events in {{informalAddress}}|north county venue|your {{informalIndustry}} celebration|event space}"

SEQUENCES = [
    {"seq_number": 1, "seq_delay_details": {"delay_in_days": 1}, "seq_variants": [
        {"variant_label": "A", "subject": S1A_SUBJ, "email_body": S1A},
        {"variant_label": "B", "subject": S1B_SUBJ, "email_body": S1B},
        {"variant_label": "C", "subject": S1C_SUBJ, "email_body": S1C},
        {"variant_label": "D", "subject": S1D_SUBJ, "email_body": S1D},
    ]},
    {"seq_number": 2, "seq_delay_details": {"delay_in_days": 2}, "seq_variants": [
        {"variant_label": "A", "subject": "", "email_body": S2A},
        {"variant_label": "B", "subject": "", "email_body": S2B},
        {"variant_label": "C", "subject": "", "email_body": S2C},
    ]},
    {"seq_number": 3, "seq_delay_details": {"delay_in_days": 5}, "seq_variants": [
        {"variant_label": "A", "subject": S3A_SUBJ, "email_body": S3},
        {"variant_label": "B", "subject": S3B_SUBJ, "email_body": S3},
        {"variant_label": "C", "subject": S3C_SUBJ, "email_body": S3},
        {"variant_label": "D", "subject": S3D_SUBJ, "email_body": S3},
    ]},
    {"seq_number": 4, "seq_delay_details": {"delay_in_days": 5}, "seq_variants": [
        {"variant_label": "A", "subject": "", "email_body": S4},
        {"variant_label": "B", "subject": "", "email_body": S4},
        {"variant_label": "C", "subject": "", "email_body": S4},
    ]},
]

# ============================================================== VALIDATORS =====
def nested_spintax_issues(s):
    depth, issues, i = 0, [], 0
    while i < len(s):
        if s[i:i+2] == "{{":
            close = s.find("}}", i)
            if close == -1:
                break
            i = close + 2
            continue
        if s[i] == "{":
            depth += 1
            if depth > 1:
                issues.append((i, s[max(0, i-30):i+40]))
            i += 1
            continue
        if s[i] == "}":
            depth = max(0, depth - 1)
            i += 1
            continue
        i += 1
    return issues

UNIVERSAL_SPAM = {"free", "save", "savings", "$", "100%", "guarantee", "guaranteed",
                  "limited time", "act now", "risk-free", "no obligation", "cheap",
                  "best price", "unbeatable", "click here"}

def check_all():
    problems = []
    for step in SEQUENCES:
        n = step["seq_number"]
        for v in step["seq_variants"]:
            tag = f"S{n}{v['variant_label']}"
            for field in ("subject", "email_body"):
                s = v[field]
                if not s:
                    continue
                if nested_spintax_issues(s):
                    problems.append(f"{tag}.{field}: NESTED SPINTAX {nested_spintax_issues(s)[:1]}")
                if "{{{" in s:
                    problems.append(f"{tag}.{field}: contains '{{{{{{'")
                if "}}}" in s:
                    problems.append(f"{tag}.{field}: contains '}}}}}}'")
            blob = (v["subject"] + " " + v["email_body"]).lower()
            for w in UNIVERSAL_SPAM:
                if w in blob:
                    problems.append(f"{tag}: spam word '{w}'")
            if re.search(r"\d+\s*%", blob):
                problems.append(f"{tag}: numeric % claim")
    return problems


def curl(method, path, payload=None, tries=7):
    url = f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}"
    args = ["curl", "-s", "-X", method, url, "-w", "\n%{http_code}"]
    if payload is not None:
        args += ["-H", "Content-Type: application/json", "-d", json.dumps(payload)]
    delay = 4
    for _ in range(tries):
        out = subprocess.run(args, capture_output=True, text=True, timeout=120).stdout
        body, _, code = out.rpartition("\n")
        if code == "429":
            time.sleep(delay); delay = min(delay * 2, 40); continue
        return code, body
    return "429", "rate-limited"


def deploy():
    print("\n--- create ---")
    code, body = curl("POST", "/campaigns/create", {"name": CAMPAIGN_NAME, "client_id": None})
    print(code, body[:200]); cid = json.loads(body)["id"]; time.sleep(3)
    print("--- schedule ---")
    code, body = curl("POST", f"/campaigns/{cid}/schedule", {
        "timezone": "America/Los_Angeles", "days_of_the_week": [1, 2, 3, 4, 5],
        "start_hour": "09:00", "end_hour": "17:00",
        "min_time_btw_emails": 40, "max_new_leads_per_day": 300})
    print(code, body[:120]); time.sleep(3)
    print("--- settings ---")
    code, body = curl("POST", f"/campaigns/{cid}/settings", {
        "track_settings": ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"],
        "stop_lead_settings": "REPLY_TO_AN_EMAIL", "send_as_plain_text": True,
        "follow_up_percentage": 40, "unsubscribe_text": ""})
    print(code, body[:120]); time.sleep(3)
    print("--- sequences ---")
    code, body = curl("POST", f"/campaigns/{cid}/sequences", {"sequences": SEQUENCES})
    print(code, body[:200]); time.sleep(3)
    code, body = curl("GET", f"/campaigns/{cid}")
    m = json.loads(body); print(f"campaign {cid}: {m.get('name')!r} status={m.get('status')}")
    code, body = curl("GET", f"/campaigns/{cid}/sequences")
    for s in json.loads(body):
        print(f"  step {s['seq_number']} delay={s['seq_delay_details']} variants={len(s.get('sequence_variants') or [])}")
    print(f"\nPREVIEW: https://app.smartlead.ai/app/email-campaign/{cid}/analytics")
    return cid


if __name__ == "__main__":
    probs = check_all()
    nv = sum(len(s["seq_variants"]) for s in SEQUENCES)
    print(f"validating {len(SEQUENCES)} steps / {nv} variants ...")
    if probs:
        print("VALIDATION FAILED:")
        for p in probs:
            print("  -", p)
        sys.exit(1)
    print("VALIDATION PASSED: flat spintax, no triple-brace, spam-clean.")
    if "--deploy" in sys.argv:
        print("\nDONE. campaign id:", deploy())
    else:
        print("(dry run — pass --deploy to create)")
