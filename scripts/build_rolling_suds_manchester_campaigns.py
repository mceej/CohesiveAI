#!/usr/bin/env python3
"""Create the Rolling Suds - Manchester, NH (Tim Richard) whitelabel campaigns
(Modern Edge / kevin@modernedge.io) — Linear COH2-171318.

Target per ticket: "Any commercial buildings, Property Management Company's etc" →
split into two campaigns (program standard, cf. El Paso / Melbourne):
  1. Commercial Businesses
  2. RE/PM/HOA (Property)

Service per ticket: Power Washing. Localized to the Manchester / southern-NH area
with a light "after a New England winter" seasonal angle. Flat spintax only
(Smartlead's parser breaks on nested spintax). Signatures use %sender-firstname% /
%sender-name% so Tim's name fills from each inbox at send time.

Run:  python3 build_rolling_suds_manchester_campaigns.py            # validate only
      python3 build_rolling_suds_manchester_campaigns.py --deploy   # validate + create (DRAFTED)
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"

BR = "<br>"
def D(s): return "<div>" + s + "</div>"

GREET_DASH = ("{{#if emailType '==' \"personal\"}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} }{{first_name}} "
              "{{else}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} }{{/if}}- ")
GREET_COMMA = "{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}}{{else}}{Hi|Hello|Hey}{{/if}},"

CO = "Rolling Suds - Manchester"

def sig(company=CO):
    return (D("{Best|Thanks|Let me know}, &nbsp;") + D("%sender-firstname%") + BR
            + D("%sender-name%") + D(company) + BR)

def body(paras, ps=None):
    out = "".join(D(p) + BR for p in paras) + sig()
    if ps:
        out += BR + "P.S. " + ps
    return out

# ============================================================ MANCHESTER: COMMERCIAL
C_NOTICED = ("I {was|was recently|am} {in the area|passing by|nearby} and {noticed|saw} "
             "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
             "{{else}}your {building|location}.{{/if}}")
C_HAPPY = ("Happy {{sl_day_of_week}}! I {am local to the area|am local} and {noticed|saw|noticed on maps|saw on maps} "
           "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
           "{{else}}your {building|location}.{{/if}}")
C_WHO = ("{We're a local|We're a family-owned|We are a local|I run a local|I own a local} {power|pressure} washing "
         "{business|company} that works with businesses around "
         "{{#if informalAddress}}{{informalAddress}}{{else}}the Manchester area{{/if}}.")
C_SERVICES = ("{We handle|We do|We take care of} {power washing|pressure washing|exterior cleaning} along with "
              "{building exteriors, sidewalks, and dumpster areas|storefronts, walkways, and concrete|"
              "entrances, siding, and concrete}.")
C_WINTER = ("{After a New England winter, building exteriors take a beating: salt and grime on the siding, stained "
            "walkways, and buildup around the entrances and dumpster pads.|"
            "Heading into the warmer months, a lot of places around here get the winter grime washed off the siding, "
            "sidewalks, and entrances.}")
C_CTA = ("{Can I send an estimate if this helps?|Can I put together an estimate?|Could this help?|"
         "Can I send more info?|Would this help?}")
C_BUMP_LEAD = ("{Wanted to check in|Just checking in|Thought I'd reach out}, as "
               "{I was in the area again.|I'll be in the area again.}")
C_BUMP_WHO = ("{I run|We're} a {pressure washing|power washing} business that "
              "{works|specializes|works mainly} in the {{#if informalAddress}}{{informalAddress}}{{else}}Manchester{{/if}} area.")
C_BUMP_CTA = ("{Can give an estimate if this helps?|Can give an estimate?|Could this help?|"
              "Can share more info?|Can swing by and give an estimate?}")

C_OPENERS = [
    ("{power|pressure} washing for your {{#if informalIndustry}}{{informalIndustry}}{{else}}building{{/if}}",
     body([GREET_DASH + C_NOTICED, C_WHO, C_CTA])),
    ("{Power|Pressure} {Washing|washing}",
     body([GREET_DASH + C_NOTICED, C_WHO, C_SERVICES, C_CTA])),
    ("{{#if informalIndustry}}{{informalIndustry}} washing?{{else}}{Power|Pressure} washing for your building?{{/if}}",
     body([GREET_DASH + C_NOTICED, C_WHO, C_WINTER, C_CTA])),
    ("{Power|Pressure} washing services?",
     body([C_HAPPY, C_WHO, C_SERVICES, C_CTA])),
    ("Your {{#if informalIndustry}}{{informalIndustry}}{{else}}building{{/if}}",
     body([GREET_DASH + C_NOTICED, C_WHO, C_SERVICES, C_CTA],
          ps=("{the walk-through's on us|no charge for the walk-through} {if that helps|if it's useful} — "
              "just {reply with a day that works|let me know a day that suits you}."))),
    ("{Saw your place|Cleaning nearby|Your storefront|Quick one|Passed by earlier}",
     body([GREET_DASH + C_NOTICED, C_WHO, C_CTA])),
]
C_BUMPS = [
    ("{{#if informalAddress}}{{informalAddress}}{{else}}Your building{{/if}}",
     body([GREET_COMMA, C_BUMP_LEAD, C_BUMP_WHO, C_SERVICES])),
    ("Will be {nearby|in the area} again",
     body([GREET_COMMA, C_BUMP_LEAD, C_BUMP_WHO, C_BUMP_CTA])),
    ("{Circling back|Checking in again|Quick follow-up|Following up}",
     body([GREET_COMMA, C_BUMP_LEAD, C_BUMP_WHO, C_BUMP_CTA])),
    ("Appointment visit",
     body([GREET_COMMA,
           "{I own|We're} a {pressure washing|power washing} business and will be {in|visiting} the area soon.",
           "Let me know and I {can drop by for an estimate?|can swing by and give an estimate?|can stop by and give a quote?}"])),
]

MANCHESTER_COMMERCIAL = {
    "name": "Rolling Suds - Manchester (Tim Richard) - Commercial Businesses",
    "timezone": "America/New_York",
    "steps": [
        {"delay": 1, "variants": C_OPENERS},
        {"delay": 8, "variants": C_BUMPS},
    ],
}

# ============================================================ MANCHESTER: RE/PM/HOA
P_NOTICED = ("I {was|was recently|am} {in the area|passing by|nearby} and {noticed|saw} "
             "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
             "{{else}}one of your {properties|buildings}.{{/if}}")
P_WHO = ("{We're a local|We're a family-owned|We are a local|I run a local|I own a local} {power|pressure} washing "
         "{business|company} that works with {communities and property managers|HOAs and property managers|"
         "managed properties} around {{#if informalAddress}}{{informalAddress}}{{else}}the Manchester area{{/if}}.")
P_OPEN = ("I {wanted to reach out|am reaching out} about the exterior cleaning on the {properties|buildings} you "
          "manage{{#if informalAddress}} around {{informalAddress}}{{/if}}.")
P_BODY = ("We {handle|take care of} power washing for "
          "{HOAs, communities, and property managers|multi-family and managed properties} on a set schedule, so "
          "{walkways, siding, and common areas|building exteriors, entryways, and common areas} "
          "stay clean through the year.")
P_SERVICES = ("{We handle power washing across the property: siding, walkways, entrances, and common areas.|"
              "We do power washing for building exteriors, siding, walkways, and common areas.|"
              "Mostly building exteriors, siding, walkways, and entrances, plus the common areas.}")
P_WINTER = ("{After a New England winter, the siding, walkways, and entrances pick up a lot of salt and grime.|"
            "Heading into the warmer months, a lot of the properties around here get the winter buildup washed off "
            "the siding and walkways.}")
P_CTA = ("{Would it be worth comparing against your current setup?|Want me to put together an estimate for the property?|"
         "Can I send a quick estimate?|Could this help?|Would this help?}")
P_RECUR = ("{Do you keep the exteriors on a regular wash schedule|Is the outside cleaned on any kind of rotation|"
           "How do you handle exterior cleaning across the properties right now}?")
P_BUMP_LEAD = ("{Wanted to check in|Just checking in|Thought I'd follow up} on the exterior cleaning for the "
               "{properties|buildings} you manage.")
P_BUMP_WHO = ("{I run|We're} a {power|pressure} washing business that works with "
              "{communities and property managers|HOAs and managed properties} around "
              "{{#if informalAddress}}{{informalAddress}}{{else}}the Manchester area{{/if}}.")
P_BUMP_CTA = ("{Worth comparing against your current setup?|Can put together an estimate for the property?|"
              "Can give an estimate?|Could this help?|Can swing by and take a look?}")

P_OPENERS = [
    ("Exterior cleaning on the properties",
     body([GREET_COMMA, P_OPEN, P_BODY, "Would it be worth comparing against your current setup?"])),
    ("{power|pressure} washing for the {properties|community}",
     body([GREET_DASH + P_NOTICED, P_WHO, P_SERVICES, P_CTA])),
    ("Recurring exterior cleaning",
     body([GREET_COMMA, P_RECUR,
           "We {handle|do} recurring power washing across {properties|communities} around "
           "{{#if informalAddress}}{{informalAddress}}{{else}}the Manchester area{{/if}}, so siding, walkways, and "
           "entrances stay clean through the year.",
           "Want me to put together a {seasonal cadence|recurring plan}?"])),
    ("Your {{#if informalIndustry}}{{informalIndustry}}{{else}}properties{{/if}}",
     body([GREET_DASH + P_NOTICED, P_WHO, P_WINTER, P_CTA])),
    ("The exteriors{{#if informalAddress}} in {{informalAddress}}{{else}}?{{/if}}",
     body([GREET_COMMA, P_OPEN, P_WINTER, P_SERVICES, P_CTA])),
    ("{Siding and walkways|Common areas and entrances|Cleaning nearby|Quick one}",
     body([GREET_DASH + P_NOTICED, P_WHO, P_CTA])),
]
P_BUMPS = [
    ("{{#if informalAddress}}{{informalAddress}}{{else}}The properties{{/if}}",
     body([GREET_COMMA, P_BUMP_LEAD, P_BUMP_WHO, P_SERVICES])),
    ("Following up on the properties",
     body([GREET_COMMA, P_BUMP_LEAD, P_BUMP_WHO, P_BUMP_CTA])),
    ("Recurring exterior cleaning",
     body([GREET_COMMA, P_RECUR,
           "We {handle|do} recurring power washing across the {properties|communities}, so common areas stay clean "
           "through the year.",
           "Want me to put together a {seasonal cadence|recurring plan}?"])),
    ("{Circling back|Checking in again|Quick follow-up|Following up}",
     body([GREET_COMMA,
           "{I own|We're} a {power|pressure} washing business and will be {in|visiting} the area soon.",
           "Let me know and I {can swing by for a walk-through?|can stop by and take a look?|can drop by for an estimate?}"])),
]

MANCHESTER_PROPERTY = {
    "name": "Rolling Suds - Manchester (Tim Richard) - RE/PM/HOA",
    "timezone": "America/New_York",
    "steps": [
        {"delay": 1, "variants": P_OPENERS},
        {"delay": 6, "variants": P_BUMPS},
    ],
}

CAMPAIGNS = [MANCHESTER_COMMERCIAL, MANCHESTER_PROPERTY]
DEPLOYED = {}  # name -> id, filled after first deploy to prevent duplicates
LABELS = "ABCDEFGHIJ"


def sequences_for(camp):
    steps = []
    for i, st in enumerate(camp["steps"], start=1):
        variants = [{"variant_label": LABELS[j], "subject": s, "email_body": b}
                    for j, (s, b) in enumerate(st["variants"])]
        steps.append({"seq_number": i, "seq_delay_details": {"delay_in_days": st["delay"]},
                      "seq_variants": variants})
    return steps

# ============================================================== VALIDATORS =====
def nested_spintax_issues(s):
    depth, issues, i = 0, [], 0
    while i < len(s):
        if s[i:i+2] == "{{":
            close = s.find("}}", i)
            if close == -1:
                break
            i = close + 2; continue
        if s[i] == "{":
            depth += 1
            if depth > 1:
                issues.append((i, s[max(0, i-30):i+40]))
            i += 1; continue
        if s[i] == "}":
            depth = max(0, depth - 1); i += 1; continue
        i += 1
    return issues

UNIVERSAL_SPAM = {"free", "save", "savings", "100%", "guarantee", "guaranteed",
                  "limited time", "act now", "risk-free", "no obligation", "cheap",
                  "best price", "unbeatable", "click here", "discount", "%"}

def check():
    problems = []
    for camp in CAMPAIGNS:
        for step in sequences_for(camp):
            for v in step["seq_variants"]:
                tag = f"{camp['name'].split(' - ')[-1][:10]}/S{step['seq_number']}{v['variant_label']}"
                for field in ("subject", "email_body"):
                    s = v[field]
                    if nested_spintax_issues(s):
                        problems.append(f"{tag}.{field}: NESTED {nested_spintax_issues(s)[:1]}")
                    if "{{{" in s or "}}}" in s:
                        problems.append(f"{tag}.{field}: triple-brace")
                    if s.count("{{") != s.count("}}"):
                        problems.append(f"{tag}.{field}: unbalanced double-brace")
                blob = (v["subject"] + " " + v["email_body"]).lower()
                for w in UNIVERSAL_SPAM:
                    if w == "%":
                        if "%" in blob.replace("%sender-firstname%", "").replace("%sender-name%", ""):
                            problems.append(f"{tag}: stray %")
                        continue
                    hit = re.search(r"\b" + re.escape(w) + r"\b", blob) if re.fullmatch(r"[a-z ]+", w) else (w in blob)
                    if hit:
                        problems.append(f"{tag}: spam '{w}'")
                if re.search(r"\$\d", blob):
                    problems.append(f"{tag}: dollar amount")
    return problems


def curl(method, path, payload=None, tries=8):
    url = f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}"
    args = ["curl", "-s", "-X", method, url, "-w", "\n%{http_code}"]
    if payload is not None:
        args += ["-H", "Content-Type: application/json", "-d", json.dumps(payload)]
    d = 6
    for _ in range(tries):
        out = subprocess.run(args, capture_output=True, text=True, timeout=120).stdout
        b, _, c = out.rpartition("\n")
        if c == "429" or "rate limit" in b.lower():
            time.sleep(d); d = min(d*2, 45); continue
        return c, b
    return "429", "rate-limited"


def deploy_one(camp):
    code, bdy = curl("POST", "/campaigns/create", {"name": camp["name"], "client_id": None})
    cid = json.loads(bdy)["id"]; time.sleep(3)
    sc1, _ = curl("POST", f"/campaigns/{cid}/schedule", {
        "timezone": camp["timezone"], "days_of_the_week": [1, 2, 3, 4, 5],
        "start_hour": "09:00", "end_hour": "17:00",
        "min_time_btw_emails": 40, "max_new_leads_per_day": 300}); time.sleep(3)
    sc2, _ = curl("POST", f"/campaigns/{cid}/settings", {
        "track_settings": ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"],
        "stop_lead_settings": "REPLY_TO_AN_EMAIL", "send_as_plain_text": True,
        "follow_up_percentage": 40, "unsubscribe_text": ""}); time.sleep(3)
    sc, sb = curl("POST", f"/campaigns/{cid}/sequences", {"sequences": sequences_for(camp)}); time.sleep(3)
    print(f"  cid={cid}  schedule={sc1}  settings={sc2}  sequences={sc}  {camp['name']}")
    return cid


if __name__ == "__main__":
    probs = check()
    nv = sum(len(s["seq_variants"]) for c in CAMPAIGNS for s in sequences_for(c))
    print(f"validating {len(CAMPAIGNS)} campaigns / {nv} variants ...")
    if probs:
        print("VALIDATION FAILED:"); [print("  -", p) for p in probs]; sys.exit(1)
    print("VALIDATION PASSED: flat spintax, balanced braces, no triple-brace, spam-clean.")
    if "--deploy" in sys.argv:
        print("\n--- creating Manchester campaigns (DRAFTED) ---")
        ids = dict(DEPLOYED)
        for camp in CAMPAIGNS:
            if camp["name"] in DEPLOYED:
                print(f"  (skip, already live: {DEPLOYED[camp['name']]})  {camp['name']}"); continue
            ids[camp["name"]] = deploy_one(camp)
        json.dump(ids, open("/tmp/rolling_suds_manchester_ids.json", "w"))
        print("\nIDS:", json.dumps(ids, indent=2))
    else:
        print("(dry run -- pass --deploy to create)")
