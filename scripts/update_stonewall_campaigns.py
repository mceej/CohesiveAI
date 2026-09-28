#!/usr/bin/env python3
"""Update the 3 Stonewall Insurance Group (Jeff DeMarey) campaigns — Linear COH2-171978.

v2: keeps the client's revised voice (from the "Example Outreach" Google Doc) but adds
natural spintax for per-send deliverability. Each paragraph is WHOLE-SENTENCE spintax
(client's approved wording as option 1 + 2 clean alternatives), so no awkward
mid-sentence combinations. Greeting {Hi|Hello} + {{first_name}} via emailType
conditional; sign-off {Best|Thanks|Appreciate it}. Flat spintax only (Smartlead's
parser breaks on nested). Updates in place using existing step + variant IDs.

Run:  python3 update_stonewall_campaigns.py            # validate + render preview
      python3 update_stonewall_campaigns.py --deploy   # push updates to Smartlead
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"

def D(s): return "<div>" + s + "</div>"
BRDIV = "<div><br></div>"
GREET = "{{#if emailType '==' \"personal\"}}{Hi|Hello} {{first_name}}{{else}}{Hi|Hello}{{/if}} - "

SIGNOFF = "{Best|Thanks|Appreciate it},"
SIG_FULL = D(SIGNOFF) + D("%sender-firstname%") + BRDIV + D("%sender-name%") + D("Stonewall Insurance Group")
SIG_SHORT = D(SIGNOFF) + D("%sender-firstname%") + D("Stonewall Insurance Group")


def email_body(paras, sig):
    """paras: list of paragraph strings (may contain spintax); greeting prepends the first."""
    blocks = [D(GREET + paras[0])] + [D(p) for p in paras[1:]]
    return BRDIV.join(blocks) + BRDIV + sig


# reusable spintax fragments shared across campaigns
CTA_COMPARE = ("{Want me to put together a quick comparison against what you have now?|"
               "Happy to run a quick comparison against your current policy.|"
               "If it'd help, I can put together a side-by-side with what you have now.}")
CTA_RENEWAL = ("{If you're up for renewal, I can run the numbers.|"
               "If you're coming up on renewal, happy to run the numbers.|"
               "If renewal's on the horizon, I can pull the numbers together.}")
LINE_RENEWAL_CURIOUS = ("{if you're coming up on renewal, or just curious how your rate compares, we can help.|"
                        "whether you're up for renewal soon or just want to see how your rate stacks up, we can help.|"
                        "if renewal's coming up - or you're just curious how your rate compares - we can help.}")
CTA_QUICK = ("{Want me to put together a quick comparison?|Happy to put together a quick comparison.|"
             "Want a quick side-by-side?}")
LINE_REVIEWED = ("{when did you last have your shop's coverage reviewed?|"
                 "when was the last time your shop's coverage got a real look?|"
                 "has anyone reviewed your shop's coverage lately?}")
FU1 = ["{still worth a quick comparison on your shop's coverage?|"
       "still worth a quick look at your shop's coverage?|"
       "is a quick comparison on your coverage still worth doing?}"]
FU2_CLOSE = ("{Happy to check your current limits and flag anything thin - want me to?|"
             "I can check your current limits and flag anything thin - want me to?|"
             "Happy to look over your current limits and point out anything light - want me to?}")

# ================================================================ CAMPAIGN COPY
CLASSIC = {
    "id": 3541152, "name": "Classic Car & Motorcycle Businesses",
    "seq1_id": 9288720, "seq2_id": 9288721, "seq3_id": 9288722,
    "variants": [
        ("A", 6656367, "classic car shops",
         [LINE_REVIEWED,
          "{We focus on insurance for classic-car and motorcycle businesses - museums, restoration shops, dealers - so the specialty cover a generic policy misses actually gets handled.|"
          "We handle insurance for classic-car and motorcycle businesses - museums, restoration shops, dealers - so the specialty coverage a generic policy skips actually gets covered.|"
          "We work with classic-car and motorcycle businesses - museums, restoration shops, dealers - and cover the specialty risks a generic policy tends to miss.}",
          CTA_COMPARE], SIG_FULL),
        ("B", 6656368, "the classic car side",
         ["{we handle business insurance for classic-car and motorcycle businesses - built around the risks a generic policy tends to miss.|"
          "we do business insurance for classic-car and motorcycle businesses - built around the risks a standard policy tends to skip.|"
          "we cover classic-car and motorcycle businesses, with the specialty risks a generic policy usually misses built in.}",
          "{The piece most shops miss is garagekeepers - protecting customers' collector vehicles while they're in your care.|"
          "The coverage most shops overlook is garagekeepers - it protects customers' collector vehicles while they're in your care.|"
          "Where most shops come up short is garagekeepers - the protection for customers' collector vehicles in your care.}",
          CTA_RENEWAL], SIG_FULL),
        ("C", 6656369, "your restoration shop",
         [LINE_RENEWAL_CURIOUS,
          "{We specialize in classic-car and motorcycle businesses.|We work specifically with classic-car and motorcycle businesses.|Classic-car and motorcycle businesses are what we focus on.}",
          CTA_QUICK], SIG_SHORT),
        ("D", 6656370, "classic car shops",
         ["{is your classic-car business on a specialty policy, or a generic one?|is your classic-car business covered under a specialty policy, or a generic one?|are you running a specialty policy on your classic-car business, or a generic one?}",
          "{We specialize in insurance for classic-car and motorcycle businesses - happy to run a quick comparison.|We focus on classic-car and motorcycle businesses - happy to put together a quick comparison.|Classic-car and motorcycle businesses are our specialty - I can run a quick comparison.}"], SIG_SHORT),
    ],
    "fu1": FU1,
    "fu2": ["{the thing most classic-car shops find out too late is a gap in garagekeepers - customers' vehicles in your care.|"
            "what most classic-car shops catch too late is a gap in garagekeepers - customers' vehicles in your care.|"
            "the gap most classic-car shops miss until it matters is garagekeepers - customers' vehicles in your care.}",
            FU2_CLOSE],
}

REPAIR = {
    "id": 3541153, "name": "Non-Classic Auto Repair",
    "seq1_id": 9288726, "seq2_id": 9288727, "seq3_id": 9288728,
    "variants": [
        ("A", 6656379, "your repair shop",
         [LINE_REVIEWED,
          "{We focus on insurance for auto repair and body shops - garage liability and garagekeepers, built around how a shop actually runs.|"
          "We handle insurance for auto repair and body shops - garage liability and garagekeepers, built around how a shop actually operates.|"
          "We work with auto repair and body shops - garage liability and garagekeepers, set up around how a shop actually runs.}",
          CTA_COMPARE], SIG_FULL),
        ("B", 6656380, "auto shops",
         ["{we handle business insurance for auto repair and body shops - built around the risks a generic policy tends to miss.|"
          "we do business insurance for auto repair and body shops - built around the risks a standard policy tends to skip.|"
          "we cover auto repair and body shops, with the risks a generic policy usually misses built in.}",
          "{The piece most shops are thin on is garagekeepers - customers' vehicles while they're in your care.|"
          "The coverage most shops are light on is garagekeepers - customers' vehicles while they're in your care.|"
          "Where most shops come up short is garagekeepers - customers' vehicles in your care.}",
          CTA_RENEWAL], SIG_FULL),
        ("C", 6656381, "your repair shop",
         [LINE_RENEWAL_CURIOUS,
          "{We specialize in auto repair and body shops.|We work specifically with auto repair and body shops.|Auto repair and body shops are what we focus on.}",
          CTA_QUICK], SIG_SHORT),
        ("D", 6656382, "auto shops",
         ["{is your shop covered for garagekeepers, or just general liability?|does your shop carry garagekeepers, or just general liability?|are you covered for garagekeepers, or just general liability?}",
          "{We specialize in insurance for auto repair and body shops - happy to run a quick comparison.|We focus on auto repair and body shops - happy to put together a quick comparison.|Auto repair and body shops are our specialty - I can run a quick comparison.}"], SIG_SHORT),
    ],
    "fu1": FU1,
    "fu2": ["{the thing most repair shops find out too late is a gap in garagekeepers - customers' cars in your care.|"
            "what most repair shops catch too late is a gap in garagekeepers - customers' cars in your care.|"
            "the gap most repair shops miss until it matters is garagekeepers - customers' cars in your care.}",
            FU2_CLOSE],
}

DETAIL = {
    "id": 3541154, "name": "Auto Detailing Shops",
    "seq1_id": 9288729, "seq2_id": 9288730, "seq3_id": 9288731,
    "variants": [
        ("A", 6656383, "your detail shop",
         [LINE_REVIEWED,
          "{We focus on insurance for auto detailing shops - general liability and garagekeepers for customers' vehicles in your care.|"
          "We handle insurance for auto detailing shops - general liability and garagekeepers for customers' vehicles in your care.|"
          "We work with auto detailing shops - general liability and garagekeepers for the customers' vehicles in your care.}",
          CTA_COMPARE], SIG_FULL),
        ("B", 6656384, "detailing shops",
         ["{we handle business insurance for auto detailing shops - built around the risks a generic policy tends to miss.|"
          "we do business insurance for auto detailing shops - built around the risks a standard policy tends to skip.|"
          "we cover auto detailing shops, with the risks a generic policy usually misses built in.}",
          "{The piece most detail shops are thin on is garagekeepers - customers' cars while they're on your lot.|"
          "The coverage most detail shops are light on is garagekeepers - customers' cars while they're on your lot.|"
          "Where most detail shops come up short is garagekeepers - customers' cars while they're on your lot.}",
          CTA_RENEWAL], SIG_FULL),
        ("C", 6656385, "your detail shop",
         [LINE_RENEWAL_CURIOUS,
          "{We specialize in auto detailing shops.|We work specifically with auto detailing shops.|Auto detailing shops are what we focus on.}",
          CTA_QUICK], SIG_SHORT),
        ("D", 6656386, "detailing shops",
         ["{is your detail shop covered for customers' vehicles, or just general liability?|does your detail shop cover customers' vehicles, or just general liability?|are you covered for customers' vehicles, or just general liability?}",
          "{We specialize in insurance for auto detailing shops - happy to run a quick comparison.|We focus on auto detailing shops - happy to put together a quick comparison.|Auto detailing shops are our specialty - I can run a quick comparison.}"], SIG_SHORT),
    ],
    "fu1": FU1,
    "fu2": ["{the thing most detail shops find out too late is a gap in garagekeepers - customers' vehicles in your care.|"
            "what most detail shops catch too late is a gap in garagekeepers - customers' vehicles in your care.|"
            "the gap most detail shops miss until it matters is garagekeepers - customers' vehicles in your care.}",
            FU2_CLOSE],
}

CAMPAIGNS = [CLASSIC, REPAIR, DETAIL]


def sequences_for(c):
    variants = [{"id": vid, "variant_label": lbl, "subject": subj, "email_body": email_body(paras, sig)}
                for (lbl, vid, subj, paras, sig) in c["variants"]]
    return [
        {"id": c["seq1_id"], "seq_number": 1, "seq_delay_details": {"delay_in_days": 1}, "seq_variants": variants},
        {"id": c["seq2_id"], "seq_number": 2, "seq_delay_details": {"delay_in_days": 3},
         "subject": "", "email_body": email_body(c["fu1"], SIG_SHORT)},
        {"id": c["seq3_id"], "seq_number": 3, "seq_delay_details": {"delay_in_days": 4},
         "subject": "", "email_body": email_body(c["fu2"], SIG_SHORT)},
    ]

# ================================================================= VALIDATION =====
def nested_spintax_issues(s):
    depth, issues, i = 0, [], 0
    while i < len(s):
        if s[i:i+2] == "{{":
            close = s.find("}}", i)
            if close == -1: break
            i = close + 2; continue
        if s[i] == "{":
            depth += 1
            if depth > 1: issues.append(i)
            i += 1; continue
        if s[i] == "}":
            depth = max(0, depth - 1); i += 1; continue
        i += 1
    return issues

SPAM = {"free", "save", "guarantee", "guaranteed", "risk-free", "no obligation", "act now",
        "limited time", "click here", "cheap", "discount", "100%", "%"}

def check():
    problems = []
    for c in CAMPAIGNS:
        for step in sequences_for(c):
            rows = [(v["subject"], v["email_body"]) for v in step.get("seq_variants", [])] \
                   or [(step.get("subject", ""), step["email_body"])]
            for subj, body in rows:
                for nm, s in (("subject", subj), ("body", body)):
                    if nested_spintax_issues(s): problems.append(f"{c['name']} S{step['seq_number']} {nm}: NESTED")
                    if "{{{" in s or "}}}" in s: problems.append(f"{c['name']} S{step['seq_number']} {nm}: triple-brace")
                    if s.count("{{") != s.count("}}"): problems.append(f"{c['name']} S{step['seq_number']} {nm}: unbalanced")
                blob = (subj + " " + body).lower()
                for w in SPAM:
                    if w == "%":
                        if "%" in blob.replace("%sender-firstname%", "").replace("%sender-name%", ""):
                            problems.append(f"{c['name']} S{step['seq_number']}: stray %")
                        continue
                    if re.search(r"\b" + re.escape(w) + r"\b", blob):
                        problems.append(f"{c['name']} S{step['seq_number']}: spam '{w}'")
    return problems


def spin_count(body):
    """Total spintax option combinations in a body (product of option counts)."""
    n = 1
    for m in re.finditer(r"(?<!\{)\{([^{}]*\|[^{}]*)\}", body):
        n *= (m.group(1).count("|") + 1)
    return n


def render(s, fn="John", pick=0):
    s = re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}", r"\1", s, flags=re.S)
    s = s.replace("{{first_name}}", fn).replace("%sender-firstname%", "David").replace("%sender-name%", "David Stone")
    while True:
        m = re.search(r"\{([^{}]*\|[^{}]*)\}", s)
        if not m: break
        opts = m.group(1).split("|")
        s = s[:m.start()] + opts[min(pick, len(opts) - 1)] + s[m.end():]
    s = s.replace("</div>", "\n").replace("<div>", "").replace("<br>", "").replace("&nbsp;", " ")
    return re.sub(r"\n{3,}", "\n\n", s).strip()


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
            time.sleep(d); d = min(d * 2, 45); continue
        return c, b
    return "429", "rate-limited"


if __name__ == "__main__":
    probs = check()
    print(f"validating 3 campaigns / {sum(len(c['variants'])+2 for c in CAMPAIGNS)} email bodies ...")
    if probs:
        print("VALIDATION FAILED:"); [print("  -", p) for p in probs]; sys.exit(1)
    print("VALIDATION PASSED: flat spintax, balanced braces, spam-clean.\n")

    a = CLASSIC["variants"][0]
    print("=" * 70)
    print(f"Classic Car A — {spin_count(email_body(a[3], SIG_FULL))} combinations")
    print("SUBJECT:", a[2]); print(render(email_body(a[3], SIG_FULL)))
    print("\n--- same variant, alternate spintax pick ---")
    print(render(email_body(a[3], SIG_FULL), pick=2))
    print("=" * 70)

    if "--deploy" in sys.argv:
        print("\n--- pushing updates in place ---")
        for c in CAMPAIGNS:
            code, body = curl("POST", f"/campaigns/{c['id']}/sequences", {"sequences": sequences_for(c)})
            print(f"  {c['id']}  {code}  {c['name']}")
            time.sleep(4)
        print("done.")
    else:
        print("\n(dry run -- pass --deploy to push)")
