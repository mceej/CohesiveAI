#!/usr/bin/env python3
"""Create the Smartlead campaign + sequences for Higginbotham Insurance
(Linear COH2-170299).

Forks the operator-approved insurance template (campaign 3392076,
"Draft template for Insurance Business Outreach to Local Businesses"),
FLATTENS all nested spintax to comply with reference_smartlead_nested_spintax_bug,
and swaps the signature to the client's requested David Curry block.

Campaign: "Higginbotham Insurance - Business Insurance"
Targets (applied at scrape time, not Smartlead): Contractors, Restaurants,
Trucking; 5+ employees; whitelist GA/AL; blocklist insurance company/firm.

Run:  python3 build_higginbotham_campaign.py            # validate only (dry)
      python3 build_higginbotham_campaign.py --deploy   # validate + create live
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"
CAMPAIGN_NAME = "Higginbotham Insurance - Business Insurance"

# --- greeting + signature building blocks (double-quoted; escape inner ") ----
GREET_DASH = ("{{#if emailType '==' \"personal\"}}"
              "{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{first_name}}"
              "{{else}}{Hi |Hello |Hey |Happy {{sl_day_of_week}} |Good {{sl_time_of_day}} }{{/if}}")
GREET_COMMA = ("{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}}"
               "{{else}}{Hi|Hello|Hey}{{/if}},")
BR = "<div><br></div>"
SIG = ("<div>{Best|Thanks|Kind regards},&nbsp;</div>"
       "<div>%sender-firstname%</div>"
       "<div><br></div>"
       "<div>David Curry, CIC, CPIA</div>"
       "<div>Vice President</div>"
       "<div>Higginbotham Insurance</div>")

def D(s):  # wrap a line in a <div>
    return "<div>" + s + "</div>"

# ====================================================================== STEP 1
# Greeting + "- " + opener. Reference variants are already flat — kept verbatim.
S1A_BODY = (
    D(GREET_DASH + "- {I work with other businesses nearby and noticed your company.|"
      "I partner with other local businesses and saw your business.|"
      "I help other businesses locally and came across your company.|"
      "I work with other local operators and noticed your business.}")
    + BR
    + D("{We're a local insurance agency that partners with other businesses nearby.|"
        "We're a local insurance brokerage serving other businesses locally.|"
        "I run a local insurance agency that helps other businesses nearby.}")
    + BR
    + D("{How much are you paying for your current coverage right now? Good chance we can beat it.|"
        "What are you paying for your business insurance today? Happy to benchmark.|"
        "Would it be useful to get a quick rate comparison for your current policy?}")
    + BR + SIG)

S1B_BODY = (
    D(GREET_DASH + "- {I came across your business while searching online.|"
      "I found your company while browsing my maps.|"
      "I discovered your business on my phone.|"
      "I happened to see your listing while looking around online.}")
    + BR
    + D("{We're an independent insurance brokerage that works with businesses like yours.|"
        "We're an insurance agency that partners with other businesses.|"
        "I run an insurance brokerage that helps other businesses with their coverage.}")
    + BR
    + D("{Want me to send over a quick quote so you have something to compare?|"
        "Mind if I pull a sample rate for your coverage?|"
        "Would a quick rate comparison be useful?}")
    + BR + SIG)

S1C_BODY = (
    D(GREET_DASH + "- {we put together quick rate comparisons for businesses considering a change on their insurance.|"
      "we help businesses benchmark their current coverage and pricing.|"
      "we run quick comparisons on business insurance for companies looking to lower premiums.|"
      "we put together side-by-side quotes for businesses wanting a baseline on their coverage.}")
    + BR
    + D("{We're an independent insurance agency.|"
        "We're an independent insurance brokerage that works with businesses on their coverage.|"
        "I run an independent insurance agency that helps businesses benchmark and tighten their coverage.}")
    + BR
    + D("{Other businesses we've worked with have lowered their premiums and tightened coverage after a quick review.|"
        "Most businesses we benchmark end up with better pricing or better terms.|"
        "Businesses we work with often end up with better pricing after a side-by-side comparison.} "
        "{Want me to pull a quick comparison for you?|Open to a quick benchmark?|Worth running the numbers?}")
    + BR + SIG)

S1D_BODY = (
    D(GREET_DASH + "- {{#if informalIndustry}}{{#if informalAddress}}"
      "{found your business while looking for {{informalIndustry}} businesses online.|"
      "came across your company while searching for {{informalIndustry}} businesses in {{informalAddress}}.|"
      "was looking for {{informalIndustry}} businesses in {{informalAddress}} online and came across yours.|"
      "saw your business while searching for {{informalIndustry}} businesses nearby.}"
      "{{else}}"
      "{found your business while looking for {{informalIndustry}} businesses online.|"
      "came across your company while searching for {{informalIndustry}} businesses in your area.|"
      "was looking for {{informalIndustry}} businesses in your area online and came across yours.|"
      "saw your business while searching for {{informalIndustry}} businesses nearby.}"
      "{{/if}}{{else}}{{#if informalAddress}}"
      "{found your business while looking for local businesses online.|"
      "came across your company while searching for local businesses in {{informalAddress}}.|"
      "was looking for businesses in {{informalAddress}} online and came across yours.|"
      "saw your business while searching for local businesses nearby.}"
      "{{else}}"
      "{found your business while looking for local businesses online.|"
      "came across your company while searching for local businesses in your area.|"
      "was looking for businesses in your area online and came across yours.|"
      "saw your business while searching for local businesses nearby.}"
      "{{/if}}{{/if}}")
    + BR
    + D("{We're an independent insurance brokerage that works with other businesses.|"
        "We're a local insurance agency that helps other businesses with their coverage.|"
        "I run an insurance agency that partners with businesses like yours.}")
    + BR
    + D("{When was the last time you had your business insurance reviewed?|"
        "Curious - are you working with a broker today or going direct to the carrier?|"
        "How long has it been since your coverage was last shopped?}")
    + BR + SIG)

# subjects
S1A_SUBJ = "{your {{informalIndustry}}|your {{informalIndustry}} biz|{{informalIndustry}} biz|the {{informalIndustry}} side|your {{informalIndustry}} setup|your {{informalIndustry}} business}"
S1B_SUBJ = "{your {{informalIndustry}} in {{informalAddress}}|{{informalIndustry}} in {{informalAddress}}|{{informalAddress}} {{informalIndustry}}|the {{informalIndustry}} side in {{informalAddress}}|your {{informalIndustry}}, {{informalAddress}}|{{informalIndustry}}, {{informalAddress}} area}"
S1C_SUBJ = "{your spot in {{informalAddress}}|{{informalAddress}}|{{informalAddress}} area|local {{informalAddress}} biz|your {{informalAddress}} setup|{{informalAddress}} businesses}"
S1D_SUBJ = "{covered|covered?|sorted|sorted?|set|all set}"
S1E_SUBJ = "{%sender-name% {{sl_time_of_day}}|%sender-name% {{sl_day_of_week}}|%sender-name% {{sl_day_of_week}} {{sl_time_of_day}}|%sender-firstname% {{sl_time_of_day}}|%sender-firstname% {{sl_day_of_week}} {{sl_time_of_day}}|%sender-name%}"

# ====================================================================== STEP 2
# Same-thread bump (empty subject). Flattened to single-skeleton flat blocks.
S2AD_BODY = (
    D(GREET_COMMA) + BR
    + D("{Want me to send over|Mind if I send over|Happy to put together} a "
        "{quick quote|sample rate|baseline comparison} for your "
        "{business coverage|current policy|commercial insurance}?")
    + BR
    + D("{Takes a minute on my end - just need your renewal date and current carrier.|"
        "Happy to put it together so you have something to benchmark against.|"
        "If the numbers come in better, we go from there.}")
    + BR + SIG)

S2B_BODY = (
    D(GREET_COMMA) + BR
    + D("Are you {working with a broker|using a broker|going through an agent} "
        "{today|right now|currently}, or "
        "{handling it directly|managing it in-house|going direct with the carrier}?")
    + BR
    + D("We {often find|usually see|tend to spot} "
        "{lower premiums|better pricing|room to tighten coverage} when "
        "{comparing against direct policies|reviewing a current setup|benchmarking against the market}.")
    + BR + SIG)

S2C_BODY = (
    D(GREET_COMMA) + BR
    + D("{{#if phone_number}}"
        "{Would {{phone_number}} be the best to reach you if this could be helpful?|"
        "Is {{phone_number}} still the best number if you'd want to chat?|"
        "Would a quick call at {{phone_number}} be easier?}"
        "{{else}}"
        "{Open to a quick call if this could be helpful?|"
        "Would a quick chat be easier than email?|"
        "Easier to chat live for a few minutes?}"
        "{{/if}}")
    + BR + SIG)

# ====================================================================== STEP 3
# Reframe (new thread, subject pool). One flattened body shared across variants.
S3_BODY = (
    D(GREET_DASH + "-") + BR
    + D("When's your next {renewal|policy renewal|coverage renewal}? "
        "{Good window to shop rates|Best time to benchmark|That's when comparisons are easiest}.")
    + BR
    + D("{{#if informalIndustry}}We've helped other {{informalIndustry}} businesses "
        "{tighten coverage and lower premiums|find better pricing|cut costs without dropping coverage}."
        "{{else}}We've helped other businesses "
        "{tighten coverage and lower premiums|find better pricing|cut costs without dropping coverage}."
        "{{/if}}")
    + BR
    + D("Want me to {pull a quick comparison|put together a quote|run the numbers}?")
    + BR + SIG)

S3A_SUBJ = "{your {{informalIndustry}}|the {{informalIndustry}} biz|{{informalIndustry}} business|your {{informalIndustry}} side|local {{informalIndustry}}|{{informalIndustry}} side}"
S3B_SUBJ = "{your {{informalIndustry}}, {{informalAddress}}|{{informalIndustry}} in {{informalAddress}}|{{informalAddress}} {{informalIndustry}}|the {{informalAddress}} {{informalIndustry}}|{{informalIndustry}} biz in {{informalAddress}}|your {{informalIndustry}} in {{informalAddress}} area}"
S3C_SUBJ = "{your {{informalAddress}}|{{informalAddress}}|{{informalAddress}} businesses|local {{informalAddress}}|{{informalAddress}} setup|your spot in {{informalAddress}} area}"
S3D_SUBJ = "{handled|squared away|in good shape|dialed in|taken care of|set up}"
S3E_SUBJ = "{%sender-name% {{sl_time_of_day}}|%sender-firstname% {{sl_day_of_week}}|%sender-firstname% {{sl_day_of_week}} {{sl_time_of_day}}|%sender-name% {{sl_day_of_week}} {{sl_time_of_day}}|%sender-name% {{sl_day_of_week}}|%sender-firstname%}"

# ====================================================================== STEP 4
# Same-thread closer (empty subject). One flattened body across variants.
S4_BODY = (
    D(GREET_COMMA) + BR
    + D("Should I send over a {quick quote|sample comparison|baseline rate} for your "
        "{business coverage|current policy|commercial insurance}? "
        "Takes a {few minutes|minute or two|short call} on my end.")
    + BR
    + D("If now's not the right time, {happy to hold off|just let me know|no problem at all} "
        "and I'll circle back closer to your renewal.")
    + BR + SIG)

SEQUENCES = [
    {"seq_number": 1, "seq_delay_details": {"delay_in_days": 1}, "seq_variants": [
        {"variant_label": "A", "subject": S1A_SUBJ, "email_body": S1A_BODY},
        {"variant_label": "B", "subject": S1B_SUBJ, "email_body": S1B_BODY},
        {"variant_label": "C", "subject": S1C_SUBJ, "email_body": S1C_BODY},
        {"variant_label": "D", "subject": S1D_SUBJ, "email_body": S1D_BODY},
        {"variant_label": "E", "subject": S1E_SUBJ, "email_body": S1A_BODY},
    ]},
    {"seq_number": 2, "seq_delay_details": {"delay_in_days": 5}, "seq_variants": [
        {"variant_label": "A", "subject": "", "email_body": S2AD_BODY},
        {"variant_label": "B", "subject": "", "email_body": S2B_BODY},
        {"variant_label": "C", "subject": "", "email_body": S2C_BODY},
        {"variant_label": "D", "subject": "", "email_body": S2AD_BODY},
    ]},
    {"seq_number": 3, "seq_delay_details": {"delay_in_days": 5}, "seq_variants": [
        {"variant_label": "A", "subject": S3A_SUBJ, "email_body": S3_BODY},
        {"variant_label": "B", "subject": S3B_SUBJ, "email_body": S3_BODY},
        {"variant_label": "C", "subject": S3C_SUBJ, "email_body": S3_BODY},
        {"variant_label": "D", "subject": S3D_SUBJ, "email_body": S3_BODY},
        {"variant_label": "E", "subject": S3E_SUBJ, "email_body": S3_BODY},
    ]},
    {"seq_number": 4, "seq_delay_details": {"delay_in_days": 5}, "seq_variants": [
        {"variant_label": "A", "subject": "", "email_body": S4_BODY},
        {"variant_label": "B", "subject": "", "email_body": S4_BODY},
        {"variant_label": "C", "subject": "", "email_body": S4_BODY},
        {"variant_label": "D", "subject": "", "email_body": S4_BODY},
    ]},
]

# ============================================================== VALIDATORS =====
def nested_spintax_issues(s):
    """Flag spintax depth > 1. Skips {{...}} handlebars as units."""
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

SUBJECT_SPAM = {
    "insurance", "coverage", "premium", "premiums", "policy", "quote", "rates",
    "renewal", "claim", "deductible", "free", "save", "savings", "$", "100%",
    "guarantee", "limited time", "act now", "quick note", "quick question",
    "short note", "quick check", "fast check", "noting", "quick one",
}
BODY_SPAM = {
    "savings", "save you", "no commitment", "no obligation", "no risk",
    "no pressure", "risk-free", "money back", "cheap", "best rate",
    "lowest rate", "best price", "satisfaction guaranteed", "limited time",
    "act now", "hope this finds", "unbeatable", "guaranteed",
}

def strip_vars(b):
    return re.sub(r"%[a-z\-]+%", "", b)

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
            # subject spam (expand spintax options, check each token-ish)
            subj = v["subject"].lower()
            for w in SUBJECT_SPAM:
                if w in subj:
                    problems.append(f"{tag}.subject: spam word '{w}'")
            body = strip_vars(v["email_body"]).lower()
            for w in BODY_SPAM:
                if w in body:
                    problems.append(f"{tag}.body: spam word '{w}'")
            if re.search(r"\d+\s*%", body):
                problems.append(f"{tag}.body: numeric % claim")
            # NOTE: the real Smartlead merge-tail bug manifests as the literal
            # substrings '{{{' or '}}}' (merge tag as the first/last spintax
            # option). Those are caught by the checks above — no separate
            # per-option heuristic needed (it false-positives on safe
            # non-terminal merge tags like the reference template uses).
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
    print("\n--- creating campaign ---")
    code, body = curl("POST", "/campaigns/create", {"name": CAMPAIGN_NAME, "client_id": None})
    print("create:", code, body[:200])
    cid = json.loads(body).get("id")
    assert cid, "no campaign id returned"
    time.sleep(3)

    print("--- schedule ---")
    code, body = curl("POST", f"/campaigns/{cid}/schedule", {
        "timezone": "America/New_York",
        "days_of_the_week": [1, 2, 3, 4, 5],
        "start_hour": "09:00", "end_hour": "17:00",
        "min_time_btw_emails": 40,
        "max_new_leads_per_day": 300,
    })
    print("schedule:", code, body[:150])
    time.sleep(3)

    print("--- settings ---")
    code, body = curl("POST", f"/campaigns/{cid}/settings", {
        "track_settings": ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"],
        "stop_lead_settings": "REPLY_TO_AN_EMAIL",
        "send_as_plain_text": True,
        "follow_up_percentage": 40,
        "unsubscribe_text": "",
    })
    print("settings:", code, body[:150])
    time.sleep(3)

    print("--- sequences ---")
    code, body = curl("POST", f"/campaigns/{cid}/sequences", {"sequences": SEQUENCES})
    print("sequences:", code, body[:300])
    time.sleep(3)

    print("--- verify ---")
    code, body = curl("GET", f"/campaigns/{cid}")
    meta = json.loads(body)
    print(f"campaign {cid}: name={meta.get('name')!r} status={meta.get('status')}")
    code, body = curl("GET", f"/campaigns/{cid}/sequences")
    seqs = json.loads(body)
    for s in seqs:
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
    print("VALIDATION PASSED: flat spintax, no triple-brace, no merge-tail, spam-clean.")
    if "--deploy" in sys.argv:
        cid = deploy()
        print("\nDONE. campaign id:", cid)
    else:
        print("(dry run — pass --deploy to create the campaign)")
