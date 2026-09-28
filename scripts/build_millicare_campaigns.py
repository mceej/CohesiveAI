#!/usr/bin/env python3
"""Create the 2 MilliCare of SF Bay Area (David Copeland) campaigns
(Linear COH2-170659). Forked from the approved MilliCare style
(ref campaign 3503989). Two audiences per the ticket:
  1. Financial Firms  — corporate office / VC / PE / investment banks.
     NO {{informalAddress}} (sounds weird for financial firms).
  2. Floor Cleaning   — all other commercial floor/carpet care (uses merge tags).

Sender persona: David Copeland. emailType greeting, flat spintax, signature
spacing. MilliCare uses fresh subjects on every step (no same-thread bumps).

Run:  python3 build_millicare_campaigns.py            # validate only
      python3 build_millicare_campaigns.py --deploy   # validate + create (DRAFTED)
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"

GREET_DASH = ("{{#if emailType '==' \"personal\"}}"
              "{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{first_name}} "
              "{{else}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{/if}}")
GREET_COMMA = "{{#if emailType '==' \"personal\"}}{Hello|Hey|Hi} {{first_name}}{{else}}{Hello|Hey|Hi}{{/if}},"
BR = "<div><br></div>"
SIG = ("<div>{Best|Thanks|Let me know},</div>"
       "<div>%sender-firstname%</div>"
       "<div><br></div>"
       "<div>%sender-name%</div>"
       "<div>MilliCare of SF Bay Area</div>")

def D(s):
    return "<div>" + s + "</div>"

# =================================================== CAMPAIGN 1: FINANCIAL FIRMS
# No {{informalAddress}}, no proximity claims. Office / client-facing angle.
F_OPEN_A = (
    D(GREET_DASH + "- {I came across your firm while looking into financial offices around the Bay Area.|"
      "I work with offices and financial firms across the Bay Area on their floor and carpet care.|"
      "I help Bay Area offices keep their floors and carpets looking client-ready.}")
    + BR
    + D("{For offices like yours, the lobby carpet, the hard floors, and the client-facing areas are usually "
        "what start to show wear first.|In professional offices, it's the lobbies, conference rooms, and "
        "client-facing spaces where the floors and carpet wear first.|The carpet in lobbies and client areas, "
        "plus the hard floors in high-traffic spots, are usually the first to lose their look.}")
    + BR
    + D("{I run floor and carpet care here in the Bay Area.|I handle commercial floor and carpet care across "
        "the Bay Area.} {Want me to send a short overview of how we keep professional offices looking sharp?|"
        "Happy to send a quick overview if it's useful.}")
    + BR + SIG)

F_OPEN_B = (
    D(GREET_COMMA) + BR
    + D("{How is floor and carpet care handled across your office today?|How do you currently manage floor and "
        "carpet maintenance at the office?|What does your floor and carpet care setup look like right now?}")
    + BR
    + D("{Most firms we work with deal with steady wear in lobbies, client-facing areas, and conference rooms "
        "— the spaces that shape a first impression.|A lot of offices see recurring wear in lobbies, hallways, "
        "and the client-facing areas that get the most traffic.|Busy offices tend to run into dulling floors "
        "and tired carpet in exactly the spots clients notice.}")
    + BR
    + D("{If helpful, I can send a short overview of how other offices keep it consistent.|Happy to share how "
        "similar firms structure it.|I can put together a quick overview if that's useful.}")
    + BR + SIG)

F_BUMP_A = (
    D(GREET_COMMA) + BR
    + D("{Are you the right person for floor and carpet care, or is there an office or facilities manager I "
        "should loop in?|Are you the best contact for this, or should I be speaking with whoever manages the "
        "office?|Would you handle floor and carpet care directly, or is there someone else I should connect with?}")
    + BR
    + D("{Either way, I'm glad to send over a quick overview.|Happy to pass along a short overview either way.|"
        "I can send a brief overview of how we work with offices like yours.}")
    + BR + SIG)

F_BUMP_B = (
    D(GREET_COMMA) + BR
    + D("{How are floor and common-area issues usually handled at your office?|Noticing any tired carpet or "
        "dulling floors in the lobby or client areas lately?|Seeing any wear on the carpet, tile, or entryways "
        "around the office?}")
    + BR
    + D("{Would it be worth me sending a quick overview of how we can help?|If so, happy to share how we'd "
        "handle it on a recurring schedule.|I can put together a short overview of how we keep offices looking "
        "consistent — want me to send it?}")
    + BR + SIG)

FINANCIAL = {
    "name": "MilliCare of SF Bay Area (David Copeland) - Financial Firms",
    "openers": [F_OPEN_A, F_OPEN_B], "bumps": [F_BUMP_A, F_BUMP_B],
    "no_informal_address": True,
    "subj": {
        1: ["{Floor care?|Carpet care?|Your office floors|Who handles floor care?}",
            "{Floor and carpet care|Office floor maintenance?|Your lobby floors|Client-ready floors}"],
        2: ["{Right floor-care contact?|Floor-care contact|Quick overview|Who oversees floor care?}",
            "{Floors holding up?|Your common areas|Carpet care?|Quick floor-care note}"],
        3: ["{Your office floors|Floor care?|Keeping floors client-ready|Carpet and floor care}",
            "{Floor maintenance?|Your lobby and floors|Office floor care|Who handles floor care?}"],
        4: ["{Floor-care contact|Quick overview|Right person for floor care?|Floor care}",
            "{Floors holding up?|Carpet care?|Your common areas|Quick note on floors}"],
    },
}

# =================================================== CAMPAIGN 2: FLOOR CLEANING
# General commercial floor/carpet care. Uses {{informalIndustry}}/{{informalAddress}} with fallbacks.
IND = "{{#if informalIndustry}}{{informalIndustry}} business{{else}}business{{/if}}"
ADDR = "{{#if informalAddress}}{{informalAddress}}{{else}}the Bay Area{{/if}}"

C_OPEN_A = (
    D(GREET_DASH + "- {found your business while looking into "
      "{{#if informalIndustry}}{{informalIndustry}} businesses{{else}}businesses{{/if}} around " + ADDR + ".|"
      "came across your business while looking through "
      "{{#if informalIndustry}}{{informalIndustry}} businesses{{else}}local businesses{{/if}} in " + ADDR + ".}")
    + BR
    + D("{Most spaces deal with the same things: carpet spots in entries and hallways, tile and grout buildup, "
        "and high-traffic areas that wear down the look of the place.|In busy spaces, it's usually the "
        "entryways, hallways, and high-traffic floors and carpet that start to show wear first.}")
    + BR
    + D("{I run floor and carpet care here in the Bay Area.|I handle commercial floor and carpet care across "
        "the Bay Area.} {Want me to send a short overview of how we keep places looking sharp?|Happy to send a "
        "quick overview if it's useful.}")
    + BR + SIG)

C_OPEN_B = (
    D(GREET_COMMA) + BR
    + D("{How is floor and carpet care handled across your " + IND + " today?|How do you currently manage "
        "floor and carpet maintenance at your place?|What does your floor and carpet care setup look like right now?}")
    + BR
    + D("{Most places we work with see ongoing wear in high-traffic areas: entries, hallways, restrooms, and "
        "the carpet and hard floors that take the brunt of it.|A lot of businesses deal with recurring wear in "
        "entryways and common areas from daily use.}")
    + BR
    + D("{If helpful, I can send a short overview of how others keep it manageable.|Happy to share how similar "
        "businesses structure it.|I can send a quick overview if that's useful.}")
    + BR + SIG)

C_BUMP_A = (
    D(GREET_COMMA) + BR
    + D("{Are you the right person for floor and carpet care, or is there a facilities or office manager I "
        "should loop in?|Are you the best contact for floor and carpet care, or should I reach whoever manages "
        "the building?|Would you handle this directly, or is there someone else I should connect with?}")
    + BR
    + D("{Either way, I'm glad to send over a quick overview.|Happy to pass along a short overview either way.|"
        "I can send a brief overview of how we work with businesses like yours.}")
    + BR + SIG)

C_BUMP_B = (
    D(GREET_COMMA) + BR
    + D("{How are floor and common-area issues usually handled at your place today?|Noticing any tired carpet "
        "or dulling floors in the high-traffic areas lately?|Seeing any wear on the carpet, tile, or entryways?}")
    + BR
    + D("{Would it be worth me sending a quick overview of how we can help?|If so, happy to share how we'd "
        "handle it on a recurring schedule.|I can put together a short overview — want me to send it?}")
    + BR + SIG)

FLOOR = {
    "name": "MilliCare of SF Bay Area (David Copeland) - Floor Cleaning",
    "openers": [C_OPEN_A, C_OPEN_B], "bumps": [C_BUMP_A, C_BUMP_B],
    "no_informal_address": False,
    "subj": {
        1: ["{Floor care?|Carpet care?|Your floors|Who handles floor care?}",
            "{Floor and carpet care|Floor maintenance?|Your high-traffic areas|Keeping floors sharp}"],
        2: ["{Right floor-care contact?|Floor-care contact|Quick overview|Who oversees floor care?}",
            "{Floors holding up?|Carpet care?|Your entryways|Quick floor-care note}"],
        3: ["{Your floors|Floor care?|Floor and carpet care|Carpet care?}",
            "{Floor maintenance?|Your high-traffic areas|Who handles floor care?|Keeping floors sharp}"],
        4: ["{Floor-care contact|Quick overview|Right person for floor care?|Floor care}",
            "{Floors holding up?|Carpet care?|Your entryways|Quick note on floors}"],
    },
}

CAMPAIGNS = [FINANCIAL, FLOOR]
DELAYS = {1: 1, 2: 8, 3: 4, 4: 8}


def sequences_for(camp):
    steps = []
    for num in (1, 2, 3, 4):
        bodies = camp["openers"] if num in (1, 3) else camp["bumps"]
        subs = camp["subj"][num]
        variants = [
            {"variant_label": "A", "subject": subs[0], "email_body": bodies[0]},
            {"variant_label": "B", "subject": subs[1], "email_body": bodies[1]},
        ]
        steps.append({"seq_number": num, "seq_delay_details": {"delay_in_days": DELAYS[num]},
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

UNIVERSAL_SPAM = {"free", "save", "savings", "$", "100%", "guarantee", "guaranteed",
                  "limited time", "act now", "risk-free", "no obligation", "cheap",
                  "best price", "unbeatable", "click here"}

def check():
    problems = []
    for camp in CAMPAIGNS:
        for step in sequences_for(camp):
            for v in step["seq_variants"]:
                tag = f"{camp['name'][-16:]}/S{step['seq_number']}{v['variant_label']}"
                for field in ("subject", "email_body"):
                    s = v[field]
                    if nested_spintax_issues(s):
                        problems.append(f"{tag}.{field}: NESTED {nested_spintax_issues(s)[:1]}")
                    if "{{{" in s or "}}}" in s:
                        problems.append(f"{tag}.{field}: triple-brace")
                    if camp["no_informal_address"] and "informaladdress" in s.lower():
                        problems.append(f"{tag}.{field}: uses informalAddress (banned for Financial Firms)")
                blob = (v["subject"] + " " + v["email_body"]).lower()
                for w in UNIVERSAL_SPAM:
                    hit = re.search(r"\b" + re.escape(w) + r"\b", blob) if re.fullmatch(r"[a-z]+", w) else (w in blob)
                    if hit:
                        problems.append(f"{tag}: spam '{w}'")
                if re.search(r"\d+\s*%", blob):
                    problems.append(f"{tag}: numeric %")
    return problems


def curl(method, path, payload=None, tries=7):
    url = f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}"
    args = ["curl", "-s", "-X", method, url, "-w", "\n%{http_code}"]
    if payload is not None:
        args += ["-H", "Content-Type: application/json", "-d", json.dumps(payload)]
    d = 4
    for _ in range(tries):
        out = subprocess.run(args, capture_output=True, text=True, timeout=120).stdout
        b, _, c = out.rpartition("\n")
        if c == "429":
            time.sleep(d); d = min(d*2, 40); continue
        return c, b
    return "429", "rate-limited"


def deploy_one(camp):
    code, body = curl("POST", "/campaigns/create", {"name": camp["name"], "client_id": None})
    cid = json.loads(body)["id"]; time.sleep(2.5)
    curl("POST", f"/campaigns/{cid}/schedule", {
        "timezone": "America/Los_Angeles", "days_of_the_week": [1, 2, 3, 4, 5],
        "start_hour": "09:00", "end_hour": "17:00",
        "min_time_btw_emails": 40, "max_new_leads_per_day": 300}); time.sleep(2.5)
    curl("POST", f"/campaigns/{cid}/settings", {
        "track_settings": ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"],
        "stop_lead_settings": "REPLY_TO_AN_EMAIL", "send_as_plain_text": True,
        "follow_up_percentage": 40, "unsubscribe_text": ""}); time.sleep(2.5)
    sc, sb = curl("POST", f"/campaigns/{cid}/sequences", {"sequences": sequences_for(camp)}); time.sleep(2.5)
    print(f"  {cid}  seq={sc}  {camp['name']}")
    return cid


if __name__ == "__main__":
    probs = check()
    print(f"validating {len(CAMPAIGNS)} campaigns ...")
    if probs:
        print("VALIDATION FAILED:"); [print("  -", p) for p in probs]; sys.exit(1)
    print("VALIDATION PASSED: flat spintax, no triple-brace, spam-clean, "
          "Financial Firms has no informalAddress.")
    if "--deploy" in sys.argv:
        print("\n--- creating 2 MilliCare campaigns ---")
        ids = {camp["name"]: deploy_one(camp) for camp in CAMPAIGNS}
        json.dump(ids, open("/tmp/millicare_ids.json", "w"))
        print("\nIDS:", json.dumps(ids, indent=2))
    else:
        print("(dry run — pass --deploy to create)")
