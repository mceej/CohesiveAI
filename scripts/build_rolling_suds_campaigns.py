#!/usr/bin/env python3
"""Create the 2 Rolling Suds whitelabel campaigns (Modern Edge / kevin@modernedge.io):

  1. COH2-171299  Rolling Suds of Greensboro - Winston-Salem (Amy & Mark Reeder)
                  -> Commercial Businesses (the Triad, NC)
  2. COH2-171304  Rolling Suds of Melbourne - Palm Bay (Mike Maccarone)
                  -> Commercial / Property (the Space Coast, FL)

Forked from the current Rolling Suds template (the El Paso pair, campaigns
3556005 / 3556004, built 2026-06-26). Mirrors the live program's 2-step,
multi-variant shape: openers on step 1, same-program bump on step 2, fresh
subjects each step. Localized geography + signature + (Melbourne) expanded
services / property-manager angle. AI-tell preamble ("Hope this finds you
well") stripped so copy reads human.

Signatures use %sender-firstname% / %sender-name% so the franchise sender
name fills from each inbox at send time.

Run:  python3 build_rolling_suds_campaigns.py            # validate only
      python3 build_rolling_suds_campaigns.py --deploy   # validate + create (DRAFTED)
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"

BR = "<br>"
def D(s): return "<div>" + s + "</div>"

GREET_DASH = ("{{#if emailType '==' \"personal\"}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} }{{first_name}} "
              "{{else}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} }{{/if}}- ")
GREET_COMMA = "{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}}{{else}}{Hi|Hello|Hey}{{/if}},"

def sig(company):
    return (D("{Best|Thanks|Let me know}, &nbsp;") + D("%sender-firstname%") + BR
            + D("%sender-name%") + D(company) + BR)

def body(paras, company, ps=None):
    out = "".join(D(p) + BR for p in paras) + sig(company)
    if ps:
        out += BR + "P.S. " + ps
    return out

# ===================================================================== GREENSBORO
G_CO = "Rolling Suds of Greensboro - Winston-Salem"
G_NOTICED = ("I {was|was recently|am} {in the area|passing by|nearby} and {noticed|saw} "
             "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
             "{{else}}your {space|location}.{{/if}}")
G_HAPPY = ("Happy {{sl_day_of_week}}! I {am local to the area|am local} and {noticed|saw|noticed on maps|saw on maps} "
           "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
           "{{else}}your {space|location}.{{/if}}")
G_WHO = ("{We're a local|We're a family-owned|We are a local|I run a local|I own a local} {power|pressure} washing "
         "{business|company} that works with others around {{#if informalAddress}}{{informalAddress}}{{else}}the Triad{{/if}}.")
G_SERVICES = ("{We handle|We do|We take care of} {power washing|pressure washing|soft washing} along with "
              "{building exteriors, sidewalks, and dumpster areas|storefronts, walkways, and concrete|"
              "roofs, siding, and entrances}.")
G_CTA = ("{Can I send an estimate if this helps?|Can I put together an estimate?|Could this help?|"
         "Can I send more info?|Would this help?}")
G_BUMP_LEAD = ("{Wanted to check in|Just checking in|Thought I'd reach out}, as "
               "{I was in the area again.|I'll be in the area again.}")
G_BUMP_WHO = ("{I run|We're} a {pressure washing|power washing} business that "
              "{works|specializes|works mainly} in the {{#if informalAddress}}{{informalAddress}}{{else}}Triad{{/if}} area.")
G_BUMP_CTA = ("{Can give an estimate if this helps?|Can give an estimate?|Could this help?|"
              "Can share more info?|Can swing by and give an estimate?}")

G_OPENERS = [
    ("pressure washing for your {{#if informalIndustry}}{{informalIndustry}}{{else}}property{{/if}}",
     body([GREET_DASH + G_NOTICED, G_WHO, G_CTA], G_CO)),
    ("{Pressure|Power} {Washing|washing}",
     body([GREET_DASH + G_NOTICED, G_WHO, G_SERVICES, G_CTA], G_CO)),
    ("{{#if informalIndustry}}{{informalIndustry}} washing?{{else}}{Pressure|Power} washing for your location?{{/if}}",
     body([GREET_DASH + G_NOTICED, G_WHO, G_CTA], G_CO)),
    ("{Power|Pressure} washing services?",
     body([G_HAPPY, G_WHO, G_SERVICES, G_CTA], G_CO)),
    ("Your {{#if informalIndustry}}{{informalIndustry}}{{else}}property{{/if}}",
     body([GREET_DASH + G_NOTICED, G_WHO, G_SERVICES, G_CTA], G_CO,
          ps=("{the walk-through's on us|no charge for the walk-through} {if that helps|if it's useful} — "
              "just {reply with a day that works|let me know a day that suits you}."))),
    ("{Saw your place|Cleaning nearby|Your storefront|Quick one|Passed by earlier}",
     body([GREET_DASH + G_NOTICED, G_WHO, G_CTA], G_CO)),
]
G_BUMPS = [
    ("{{#if informalAddress}}{{informalAddress}}{{else}}Your property{{/if}}",
     body([GREET_COMMA, G_BUMP_LEAD, G_BUMP_WHO, G_SERVICES], G_CO)),
    ("Will be {nearby|in the area} again",
     body([GREET_COMMA, G_BUMP_LEAD, G_BUMP_WHO, G_BUMP_CTA], G_CO)),
    ("{Circling back|Checking in again|Quick follow-up|Following up}",
     body([GREET_COMMA, G_BUMP_LEAD, G_BUMP_WHO, G_BUMP_CTA], G_CO)),
    ("Appointment visit",
     body([GREET_COMMA,
           "{I own|We're} a {pressure washing|power washing} business and will be {in|visiting} the area soon.",
           "Let me know and I {can drop by for an estimate?|can swing by and give an estimate?|can stop by and give a quote?}"],
          G_CO)),
]

GREENSBORO = {
    "name": "Rolling Suds of Greensboro - Winston-Salem (Reeder) - Commercial Businesses",
    "timezone": "America/New_York",
    "steps": [
        {"delay": 1, "variants": G_OPENERS},
        {"delay": 8, "variants": G_BUMPS},
    ],
}

# =================================================== MELBOURNE (shared fragments)
# Split into two campaigns per the Rolling Suds program standard (cf. El Paso pair):
#   - Commercial Businesses: hotels, warehouses, self-storage, medical facilities
#   - RE/PM/HOA (Property):  multi-family, property management, HOA-management cos.
M_CO = "Rolling Suds of Melbourne - Palm Bay"
M_NOTICED = ("I {was|was recently|am} {in the area|passing by|nearby} and {noticed|saw} "
             "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
             "{{else}}your {property|location}.{{/if}}")
M_HAPPY = ("Happy {{sl_day_of_week}}! I {am local to the area|am local} and {noticed|saw|noticed on maps|saw on maps} "
           "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
           "{{else}}your {property|location}.{{/if}}")
M_SERVICES = ("{We handle power washing, soft washing, windows, and gutters, including drone-assisted washing for the "
              "spots that are tough to reach.|"
              "We do power and soft washing, window cleaning, and gutter cleaning, plus drone-assisted washing for "
              "higher or hard-to-reach areas.|"
              "Mostly roofs, siding, walkways, windows, and gutters, plus drone-assisted washing where a ladder "
              "won't cut it.}")

# --------------------------------------------------------- MELBOURNE: COMMERCIAL
MC_WHO = ("{We're a local|We're a family-owned|We are a local|I run a local|I own a local} power and soft washing "
          "{business|company} that works with businesses around "
          "{{#if informalAddress}}{{informalAddress}}{{else}}the Space Coast{{/if}}.")
MC_FL = ("{Down here the humidity and salt air are rough on buildings: streaking on the roofs, mildew on the siding, "
         "and grime on the sidewalks and entrances.|"
         "Between the salt air and the heat, building exteriors take a beating around here: dingy siding, stained "
         "walkways, and buildup around the entrances and loading areas.}")
MC_CTA = ("{Can I send an estimate if this helps?|Want me to send a quick estimate?|"
          "Could this help?|Can I send more info?|Would this help?}")
MC_BUMP_LEAD = ("{Wanted to check in|Just checking in|Thought I'd follow up}, as "
                "{I'll be in the area again.|we'll be working nearby soon.}")
MC_BUMP_WHO = ("{I run|We're} a power and soft washing business that works with businesses around "
               "{{#if informalAddress}}{{informalAddress}}{{else}}the Space Coast{{/if}}.")
MC_BUMP_CTA = ("{Can give an estimate if this helps?|Can give an estimate?|Could this help?|"
               "Can share more info?|Can swing by and give an estimate?}")

MC_OPENERS = [
    ("{soft|pressure} washing for your {{#if informalIndustry}}{{informalIndustry}}{{else}}building{{/if}}",
     body([GREET_DASH + M_NOTICED, MC_WHO, M_SERVICES, MC_CTA], M_CO)),
    ("{Soft|Pressure|Power} {Washing|washing}",
     body([GREET_DASH + M_NOTICED, MC_WHO, MC_FL, MC_CTA], M_CO)),
    ("{{#if informalIndustry}}{{informalIndustry}} exteriors?{{else}}Exterior cleaning for your building?{{/if}}",
     body([M_HAPPY, MC_WHO, M_SERVICES, MC_CTA], M_CO)),
    ("{Power|Pressure} washing services?",
     body([GREET_DASH + M_NOTICED, MC_WHO, MC_FL, M_SERVICES, MC_CTA], M_CO)),
    ("Your {{#if informalIndustry}}{{informalIndustry}}{{else}}building{{/if}}",
     body([GREET_DASH + M_NOTICED, MC_WHO, M_SERVICES, MC_CTA], M_CO,
          ps=("{the walk-through's on us|no charge for the walk-through} {if that helps|if it's useful} — "
              "just {reply with a day that works|let me know a day that suits you}."))),
    ("{Roofs and siding|The building exterior|Cleaning nearby|Quick one|Passed by earlier}",
     body([GREET_DASH + M_NOTICED, MC_WHO, MC_CTA], M_CO)),
]
MC_BUMPS = [
    ("{{#if informalAddress}}{{informalAddress}}{{else}}Your building{{/if}}",
     body([GREET_COMMA, MC_BUMP_LEAD, MC_BUMP_WHO, M_SERVICES], M_CO)),
    ("Will be {nearby|in the area} again",
     body([GREET_COMMA, MC_BUMP_LEAD, MC_BUMP_WHO, MC_BUMP_CTA], M_CO)),
    ("{Circling back|Checking in again|Quick follow-up|Following up}",
     body([GREET_COMMA, MC_BUMP_LEAD, MC_BUMP_WHO, MC_BUMP_CTA], M_CO)),
    ("Appointment visit",
     body([GREET_COMMA,
           "{I own|We're} a power and soft washing business and will be {in|visiting} the area soon.",
           "Let me know and I {can swing by and give an estimate?|can stop by and give a quote?|can drop by for an estimate?}"],
          M_CO)),
]

MELBOURNE_COMMERCIAL = {
    "name": "Rolling Suds of Melbourne - Palm Bay (Maccarone) - Commercial Businesses",
    "timezone": "America/New_York",
    "steps": [
        {"delay": 1, "variants": MC_OPENERS},
        {"delay": 6, "variants": MC_BUMPS},
    ],
}

# ----------------------------------------------------- MELBOURNE: RE/PM/HOA (PROPERTY)
MP_NOTICED = ("I {was|was recently|am} {in the area|passing by|nearby} and {noticed|saw} "
              "{{#if informalIndustry}}{your {{informalIndustry}}.|your {{informalIndustry}} nearby.}"
              "{{else}}one of your {properties|communities}.{{/if}}")
MP_WHO = ("{We're a local|We're a family-owned|We are a local|I run a local|I own a local} power and soft washing "
          "{business|company} that works with {communities and property managers|HOAs and property managers|"
          "multi-family and managed properties} around {{#if informalAddress}}{{informalAddress}}{{else}}the Space Coast{{/if}}.")
MP_OPEN = ("I {wanted to reach out|am reaching out} about the exterior cleaning on the {properties|communities} you "
           "manage{{#if informalAddress}} around {{informalAddress}}{{/if}}.")
MP_BODY = ("We {handle|take care of} power and soft washing for "
           "{HOAs, communities, and property managers|multi-family and managed properties} on a set schedule, so "
           "{walkways, siding, breezeways, and common areas|building exteriors, pool decks, and entryways} "
           "stay clean year-round.")
MP_FL = ("{Down here the humidity and salt air are rough on buildings: streaking on the roofs, mildew on the siding, "
         "and dingy walkways and breezeways.|"
         "Between the salt air and the heat, the roofs streak, the siding builds up green and black, and the "
         "walkways and pool decks pick up grime fast.}")
MP_CTA = ("{Would it be worth comparing against your current setup?|Want me to put together an estimate for the property?|"
          "Can I send a quick estimate?|Could this help?|Would this help?}")
MP_RECUR = ("{Do you keep the exteriors on a regular wash schedule|Is the outside cleaned on any kind of rotation|"
            "How do you handle exterior cleaning across the properties right now}?")
MP_BUMP_LEAD = ("{Wanted to check in|Just checking in|Thought I'd follow up} on the exterior cleaning for the "
                "{properties|communities} you manage.")
MP_BUMP_WHO = ("{I run|We're} a power and soft washing business that works with "
               "{communities and property managers|HOAs and managed properties} around "
               "{{#if informalAddress}}{{informalAddress}}{{else}}the Space Coast{{/if}}.")
MP_BUMP_CTA = ("{Worth comparing against your current setup?|Can put together an estimate for the property?|"
               "Can give an estimate?|Could this help?|Can swing by and take a look?}")

MP_OPENERS = [
    ("Exterior cleaning on the properties",
     body([GREET_COMMA, MP_OPEN, MP_BODY, "Would it be worth comparing against your current setup?"], M_CO)),
    ("{soft|pressure} washing for the {properties|community}",
     body([GREET_DASH + MP_NOTICED, MP_WHO, M_SERVICES, MP_CTA], M_CO)),
    ("Recurring exterior cleaning",
     body([GREET_COMMA, MP_RECUR,
           "We {handle|do} recurring power and soft washing across {properties|communities} around "
           "{{#if informalAddress}}{{informalAddress}}{{else}}the Space Coast{{/if}}, so roofs, siding, and walkways "
           "stay clean between seasons.",
           "Want me to put together a {seasonal cadence|recurring plan}?"], M_CO)),
    ("Your {{#if informalIndustry}}{{informalIndustry}}{{else}}properties{{/if}}",
     body([GREET_DASH + MP_NOTICED, MP_WHO, MP_FL, MP_CTA], M_CO)),
    ("The exteriors{{#if informalAddress}} in {{informalAddress}}{{else}}?{{/if}}",
     body([GREET_COMMA, MP_OPEN, MP_FL, M_SERVICES, MP_CTA], M_CO)),
    ("{Roofs, siding, and walkways|Common areas and breezeways|Cleaning nearby|Quick one}",
     body([GREET_DASH + MP_NOTICED, MP_WHO, MP_CTA], M_CO)),
]
MP_BUMPS = [
    ("{{#if informalAddress}}{{informalAddress}}{{else}}The properties{{/if}}",
     body([GREET_COMMA, MP_BUMP_LEAD, MP_BUMP_WHO, M_SERVICES], M_CO)),
    ("Following up on the properties",
     body([GREET_COMMA, MP_BUMP_LEAD, MP_BUMP_WHO, MP_BUMP_CTA], M_CO)),
    ("Recurring exterior cleaning",
     body([GREET_COMMA, MP_RECUR,
           "We {handle|do} recurring power and soft washing across the {properties|communities}, so common areas "
           "stay clean between seasons.",
           "Want me to put together a {seasonal cadence|recurring plan}?"], M_CO)),
    ("{Circling back|Checking in again|Quick follow-up|Following up}",
     body([GREET_COMMA,
           "{I own|We're} a power and soft washing business and will be {in|visiting} the area soon.",
           "Let me know and I {can swing by for a walk-through?|can stop by and take a look?|can drop by for an estimate?}"],
          M_CO)),
]

MELBOURNE_PROPERTY = {
    "name": "Rolling Suds of Melbourne - Palm Bay (Maccarone) - RE/PM/HOA",
    "timezone": "America/New_York",
    "steps": [
        {"delay": 1, "variants": MP_OPENERS},
        {"delay": 6, "variants": MP_BUMPS},
    ],
}

CAMPAIGNS = [GREENSBORO, MELBOURNE_COMMERCIAL, MELBOURNE_PROPERTY]
DEPLOYED = {"Rolling Suds of Greensboro - Winston-Salem (Reeder) - Commercial Businesses": 3556506}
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
                tag = f"{camp['name'].split(' - ')[0][-12:]}/S{step['seq_number']}{v['variant_label']}"
                for field in ("subject", "email_body"):
                    s = v[field]
                    if nested_spintax_issues(s):
                        problems.append(f"{tag}.{field}: NESTED {nested_spintax_issues(s)[:1]}")
                    if "{{{" in s or "}}}" in s:
                        problems.append(f"{tag}.{field}: triple-brace (spintax option ends in merge tag?)")
                    # spintax option ending in a merge tag right before close -> '}}}' would already be caught;
                    # also catch '{{tag}} |' boundaries that are fine. unbalanced brace check:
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
        # Optional substring filter: `--deploy Melbourne` deploys only matching campaigns.
        # Already-deployed campaigns (DEPLOYED map) are skipped to avoid duplicates.
        flt = next((a for a in sys.argv[sys.argv.index("--deploy") + 1:] if not a.startswith("-")), None)
        targets = [c for c in CAMPAIGNS if (flt is None or flt.lower() in c["name"].lower())
                   and c["name"] not in DEPLOYED]
        print(f"\n--- creating {len(targets)} Rolling Suds campaigns (DRAFTED) ---")
        for c in CAMPAIGNS:
            if c["name"] in DEPLOYED:
                print(f"  (skip, already live: {DEPLOYED[c['name']]})  {c['name']}")
        ids = dict(DEPLOYED)
        for camp in targets:
            ids[camp["name"]] = deploy_one(camp)
        json.dump(ids, open("/tmp/rolling_suds_ids.json", "w"))
        print("\nIDS:", json.dumps(ids, indent=2))
    else:
        print("(dry run -- pass --deploy to create)")
