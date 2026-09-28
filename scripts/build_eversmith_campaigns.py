#!/usr/bin/env python3
"""EverSmith FranDev (Kitchen Guard) — 4 campaigns, concise/direct copy.
Updates the EXISTING campaigns in place (keeps their IDs):
  3510551 Fire & Life Safety | 3510553 Oil & Grease |
  3510555 B2B Facility | 3510556 Restaurant & Hospitality
Sender persona Chelsea Hall. emailType greeting, flat spintax, {{#if}} fallbacks.

Run:  python3 build_eversmith_campaigns.py            # validate only
      python3 build_eversmith_campaigns.py --update   # validate + update in place
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"
CAMPAIGN_IDS = [3510551, 3510553, 3510555, 3510556]  # same order as CAMPAIGNS

GREET = ("{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}}"
         "{{else}}{Hi|Hello|Hey}{{/if}},")
BR = "<div><br></div>"
SIG = ("<div>{Best|Thanks},&nbsp;</div>"
       "<div>%sender-firstname%</div>"
       "<div><br></div>"
       "<div>Chelsea Hall</div>"
       "<div>Kitchen Guard — EverSmith Brands</div>")
ADDR = "{{#if informalAddress}}{{informalAddress}}{{else}}your area{{/if}}"
INTRO = "I lead franchise development for Kitchen Guard (EverSmith Brands, backed by The Riverside Company)."

def D(s):
    return "<div>" + s + "</div>"

# ---------------- shared follow-ups (concise) ----------------
S2 = (D(GREET) + BR
      + D("Here's the short version of why it works: fire code requires the service, so it's "
          "non-discretionary and recurring, and the filter-exchange program adds monthly revenue. "
          "Mobile crews, no storefront, protected territory.")
      + BR
      + D("EverSmith hands you the training, software, marketing, and national-accounts pipeline, so "
          "owners ramp fast.")
      + BR + D("Open to a 15-minute call to see if " + ADDR + " is a fit?")
      + BR + SIG)

S3 = (D(GREET) + BR
      + D("A lot of our owners also run THE SEALS, our sister brand — refrigeration gaskets and kitchen "
          "maintenance for the same customers and routes, so it's a second recurring revenue stream from "
          "one operation.")
      + BR
      + D("I can send the one-pager with the investment and "
          "{{#if informalAddress}}{{informalAddress}} territory{{else}}territory{{/if}} details. "
          "{Want me to send it over?|Happy to send it over.}")
      + BR + SIG)

S4 = (D(GREET) + BR
      + D("I'll leave it here so I'm not crowding your inbox. If a recurring-revenue service business "
          "{{#if informalAddress}}in {{informalAddress}}{{else}}in your area{{/if}} is ever on your radar "
          "— on its own or alongside what you run — I'm glad to walk you through it.")
      + BR + D("No rush. Just reply and I'll send the territory check and the numbers.")
      + BR + SIG)


def s1(l1, l2, cta):
    return D(GREET) + BR + D(l1) + BR + D(l2) + BR + D(cta) + BR + SIG

CAMPAIGNS = [
    {"name": "Fire & Life Safety",
     "subject": "{a franchise that fits the work you already do|a fire-code service worth owning}",
     "l1": INTRO + " You already run a fire protection and life safety business in " + ADDR
           + ", so Kitchen Guard sells to the same code-driven buyers you know.",
     "l2": "It's fire-code-mandated commercial kitchen exhaust cleaning — essential, recurring, mobile, "
           "and low-overhead.",
     "cta": "A protected " + ADDR + " territory is open. {Worth a quick look at the model and the numbers?|Open to a quick look?}"},
    {"name": "Oil & Grease",
     "subject": "{a second route on the same accounts|a recurring-revenue add-on to your grease routes}",
     "l1": INTRO + " You already run grease and oil routes through commercial kitchens in " + ADDR
           + ", so Kitchen Guard is a second route on the same accounts.",
     "l2": "It's fire-code-mandated exhaust cleaning, plus a filter-exchange program that adds recurring "
           "monthly revenue.",
     "cta": "A protected " + ADDR + " territory is open. {Worth 15 minutes to see if it fits?|Open to a quick look?}"},
    {"name": "B2B Facility",
     "subject": "{a recurring-revenue brand on the accounts you already serve|recurring revenue, same buildings}",
     "l1": INTRO + " You already send crews into commercial buildings in " + ADDR
           + ", which is the exact customer base our owners build on.",
     "l2": "Kitchen Guard is fire-code-mandated kitchen exhaust cleaning, and many owners pair it with our "
           "sister brand, THE SEALS (refrigeration gaskets), for two recurring revenue streams on the same routes.",
     "cta": "A protected " + ADDR + " territory is open. {Want me to send the model and the numbers?|Want the model and numbers?}"},
    {"name": "Restaurant & Hospitality",
     "subject": "{you already know this problem|own the fix, not the bill}",
     "l1": INTRO + " Running {{#if informalIndustry}}a {{informalIndustry}}{{else}}a restaurant{{/if}}, you "
           "already know what an overdue hood or a failed cooler gasket costs.",
     "l2": "Our two brands fix exactly that: Kitchen Guard (fire-code exhaust cleaning) and THE SEALS "
           "(refrigeration gaskets) — both essential, recurring, and mobile.",
     "cta": "A protected " + ADDR + " territory is open. {Worth a look at owning the service instead of paying for it?|Open to a quick look?}"},
]


def sequences_for(c):
    body1 = s1(c["l1"], c["l2"], c["cta"])
    return [
        {"seq_number": 1, "seq_delay_details": {"delay_in_days": 1},
         "seq_variants": [{"variant_label": "A", "subject": c["subject"], "email_body": body1}]},
        {"seq_number": 2, "seq_delay_details": {"delay_in_days": 4},
         "seq_variants": [{"variant_label": "A", "subject": "", "email_body": S2}]},
        {"seq_number": 3, "seq_delay_details": {"delay_in_days": 5},
         "seq_variants": [{"variant_label": "A", "subject": "", "email_body": S3}]},
        {"seq_number": 4, "seq_delay_details": {"delay_in_days": 6},
         "seq_variants": [{"variant_label": "A", "subject": "", "email_body": S4}]},
    ]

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
    for c in CAMPAIGNS:
        for step in sequences_for(c):
            for v in step["seq_variants"]:
                tag = f"{c['name'][:14]}/S{step['seq_number']}"
                for field in ("subject", "email_body"):
                    s = v[field]
                    if not s:
                        continue
                    if nested_spintax_issues(s):
                        problems.append(f"{tag}.{field}: NESTED {nested_spintax_issues(s)[:1]}")
                    if "{{{" in s or "}}}" in s:
                        problems.append(f"{tag}.{field}: triple-brace")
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


def update_one(c, cid):
    new = sequences_for(c)
    code, body = curl("GET", f"/campaigns/{cid}/sequences")
    existing = json.loads(body)
    by_num = {e["seq_number"]: e for e in existing}
    steps = []
    for s in new:
        ex = by_num.get(s["seq_number"], {})
        step = {"seq_number": s["seq_number"], "seq_delay_details": s["seq_delay_details"]}
        if ex.get("id"):
            step["id"] = ex["id"]
        exvars = {v.get("variant_label"): v for v in (ex.get("sequence_variants") or [])}
        sv = []
        for v in s["seq_variants"]:
            nv = {"variant_label": v["variant_label"], "subject": v["subject"], "email_body": v["email_body"]}
            if exvars.get(v["variant_label"], {}).get("id"):
                nv["id"] = exvars[v["variant_label"]]["id"]
            sv.append(nv)
        step["seq_variants"] = sv
        steps.append(step)
    pc, pb = curl("POST", f"/campaigns/{cid}/sequences", {"sequences": steps})
    time.sleep(2)
    vc, vb = curl("GET", f"/campaigns/{cid}/sequences")
    after = json.loads(vb)
    nsteps = len(after)
    nvars = sum(len(x.get("sequence_variants") or []) for x in after)
    print(f"  {cid} {c['name']:24s} post={pc} -> steps={nsteps} variants={nvars}")
    return nsteps, nvars


if __name__ == "__main__":
    probs = check()
    print(f"validating {len(CAMPAIGNS)} KG campaigns ...")
    if probs:
        print("VALIDATION FAILED:"); [print("  -", p) for p in probs]; sys.exit(1)
    print("VALIDATION PASSED.")
    if "--update" in sys.argv:
        print("\n--- updating KG campaigns in place ---")
        for c, cid in zip(CAMPAIGNS, CAMPAIGN_IDS):
            update_one(c, cid)
            time.sleep(2)
    else:
        print("(dry run — pass --update to apply to existing campaigns)")
