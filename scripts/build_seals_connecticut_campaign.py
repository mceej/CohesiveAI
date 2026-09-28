#!/usr/bin/env python3
"""Create "The SEALS - Connecticut (Greg Tuers/Chris Swit)" campaign — Linear COH2-171460.
Onboarding for The SEALS (commercial refrigeration door-gasket repair), Connecticut
territory (Danbury -> Hartford/Glastonbury). Whitelabel partner: Cohesive.

Mirrors the current standard The SEALS template (ref: 3604537 Atlanta-Marietta):
same 4-step structure (opener -> bump -> re-approach -> bump), same messaging and
variant mix. Differences applied:
  - NO references to veterans/military (ticket requirement; current template is already
    veteran-free, using "family-owned").
  - Signature localized to "Owner, The SEALS - Connecticut" (sends from Greg Tuers's
    inboxes per COH2-171398; %sender-name% fills the name).
  - Geography is dynamic via {{informalAddress}}.
  - Nested spintax FLATTENED (Smartlead's parser leaks a literal "{" on nesting).
  - Dropped the spam trigger "free" -> "complimentary" / "no-cost".

Run:  python3 build_seals_connecticut_campaign.py            # validate + preview
      python3 build_seals_connecticut_campaign.py --deploy   # create (DRAFTED)
"""
import sys, json, time, subprocess, re

KEY = "417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE = "https://server.smartlead.ai/api/v1"

NAME = "The SEALS - Connecticut (Greg Tuers/Chris Swit)"
TITLE = "Owner, The SEALS - Connecticut"

def D(s): return "<div>" + s + "</div>"
BR = "<br>"

GREET_COMMA = "{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}},{{else}}{Hi,|Hello,|Hey,|Greetings,}{{/if}}"
GREET_DASH = "{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}}{{else}}{Hi|Hello|Hey}{{/if}} - "

# ---- flattened reusable blocks -------------------------------------------------
CTA = ("{Would an inspection help?|Would a complimentary inspection help?|Could a complimentary inspection help?|"
       "Can I give an estimate if this would help?|Could this help?|Can I send more info?|Would this help?|"
       "Let me know and I can swing by for a complimentary inspection.|Happy to do a quick inspection if this could help.}")
CTA_G = ("{Would a complimentary inspection of your gaskets help?|Would an inspection of your coolers help?|"
         "Could an inspection of your fridges help?|Can I give an estimate if this would help?|Could this help?|"
         "Can I send more info?|Would this help?|Let me know and I can swing by to check your gaskets.|"
         "Happy to do a quick inspection of your coolers if this could help.}")
PS = ("{PS|P.S.|Quick note:} {if this could help, let me know a good time to swing by.|"
      "if this could help, let me know when I can swing by, happy to work around your schedule.|"
      "would there be a good number to reach you at?}")


def sig(signoff, ps=False):
    out = BR + D(signoff) + D("%sender-name%") + D(TITLE)
    if ps:
        out += BR + D(PS)
    return out


# ---- body types (flat spintax) -------------------------------------------------
def t1_local(signoff):  # "local, saw your fridges"
    return (D(GREET_COMMA)
            + BR + D("I'm local to the {{#if informalAddress}}{{informalAddress}} area{{else}}area{{/if}} and "
                     "{saw|noticed} your {fridges|coolers|refrigerators} at your "
                     "{{#if informalIndustry}}{{informalIndustry}} location{{else}}{space|store|facility}{{/if}}.")
            + BR + D("We are local {fridge|refrigeration} gasket specialists that "
                     "{help others nearby prevent leaks.|service others nearby.|service other stores nearby.}")
            + BR + D(CTA) + sig(signoff, ps=True))

def t2_family(signoff):  # "passing by, family-owned"
    return (D(GREET_DASH + "I {was|was recently|am} {in the area|passing by} and {noticed|saw} "
             "{{#if informalIndustry}}your {{informalIndustry}} location.{{else}}your {space|location}.{{/if}}")
            + BR + D("We're a {family-owned|family-operated|local} {fridge|refrigeration} gasket {company|business} "
                     "in the {{#if informalAddress}}{{informalAddress}} area{{else}}area{{/if}} that services others nearby.")
            + BR + D(CTA_G) + sig(signoff, ps=True))

def t3_owner(signoff):  # "small business owner, recognizable brands"
    return (D(GREET_COMMA)
            + BR + D("I'm a {local|nearby|community-based} {business owner|small business owner}, and I "
                     "{figure|assume|imagine} you have {several|multiple|a few} {refrigerators|fridges|coolers} at "
                     "your {{#if informalIndustry}}{{informalIndustry}}{{else}}{establishment|location}{{/if}}.")
            + BR + D("We are neighborhood commercial refrigeration gasket specialists, {working with well-known "
                     "brands|partnering with recognizable brands|helping businesses like yours}. We help keep food "
                     "and drinks cool and {extend the lifespan|prolong the life} of your {fridges|coolers|refrigerators}.")
            + BR + D("Have you had your gaskets inspected recently? We offer a complimentary, no-obligation "
                     "inspection. I'd be happy to {swing by|stop by|drop in} and take a look if it could help - plus, "
                     "it'd be great to meet you. {Just let me know|Let me know what works for you|Happy to coordinate a time}!")
            + BR + D("PS: When would be a good time for me to {stop by|come by|visit} next week?")
            + sig(signoff))

def t4_inspection():  # health-inspection bump
    return (D("{Don't you have a health inspection coming up soon?|Is your next health inspection around the corner?|"
              "Will a health inspection be happening soon at your location?} {As you know, inspectors love to ding you "
              "for faulty, moldy, or torn refrigeration gaskets.|Inspectors often flag damaged or old fridge gaskets.|"
              "Faulty or moldy fridge gaskets can easily get flagged by inspectors.} {We can help.|Our team can assist.|"
              "We specialize in preventing these issues.}")
            + BR + D("{I'm happy to stop by for a complimentary, no-obligation inspection to see if there's anything "
                     "we can do to keep your inspection scores high.|I can come by for a complimentary inspection and "
                     "see how we can help maintain your scores.|We can schedule a quick, no-cost inspection to check "
                     "your refrigeration gaskets.}")
            + BR + D("{Could this help?|Would this be helpful?|Do you think this could make a difference?}")
            + sig("{Best|Thanks|Let me know},"))

def t5_checkin():  # check-in bump
    return (D(GREET_COMMA)
            + BR + D("{Wanted to check in|Just checking in|Thought I'd reach out}, as "
                     "{I was in the area again.|I'll be in the area again.}")
            + BR + D("{I run|We're} a {fridge|refrigeration} gasket {company|business} that "
                     "{specializes|works primarily|focuses} in the area{{#if informalAddress}}, like {{informalAddress}}.{{else}}.{{/if}}")
            + BR + D(CTA_G) + sig("{Best|Thanks|Let me know},"))

def t6_oneliner():  # same-thread one-liner
    return D("{I'll|Will} be in the area again soon - let me know if I should drop by?")


# ---- flattened subjects --------------------------------------------------------
S_LEAK = "{flagging leaks|fridge leaks|your leaks|leaking?|Inspection needed|Inspection|Next inspection date|Next inspection}"
S_LOC = ("{Question about your {{#if informalIndustry}}{{informalIndustry}} location{{else}}location{{/if}}|"
         "Your location{{#if informalAddress}} in {{informalAddress}}{{else}}?{{/if}}|Coolers?|Fridges?}")
S_GASKET = ("{Your {{#if informalIndustry}}{{informalIndustry}}{{else}}space{{/if}}|Your fridge gaskets?|"
            "Your cooler gaskets?|fridge gasket repairs?|cooler gasket leaks?}")
S_APPT = ("{Appointment visit|Will be nearby again|Will be in the area again|"
          "In area today ({{sl_day_of_week}}) and next few days|In area today (this {{sl_time_of_day}}) and next few days}")

# ---- sequence assembly (mirrors template layout) -------------------------------
STEPS = [
    {"delay": 1, "variants": [
        ("A", S_LEAK, t1_local("{Best|Thanks|Let me know},")),
        ("B", S_LOC, t1_local("Best regards,")),
        ("C", S_LOC, t2_family("{Best|Thanks|Let me know},")),
        ("D", S_GASKET, t3_owner("Best regards,")),
    ]},
    {"delay": 4, "variants": [
        ("A", S_APPT, t4_inspection()),
        ("B", S_APPT, t5_checkin()),
        ("C", "", t6_oneliner()),
    ]},
    {"delay": 8, "variants": [
        ("A", S_LEAK, t1_local("{Best|Thanks|Let me know},")),
        ("B", S_LEAK, t2_family("{Best|Thanks|Let me know},")),
        ("C", S_GASKET, t1_local("Best regards,")),
        ("D", S_GASKET, t2_family("{Best|Thanks|Let me know},")),
        ("E", S_LOC, t1_local("Best regards,")),
        ("F", S_LOC, t2_family("{Best|Thanks|Let me know},")),
        ("G", S_GASKET, t3_owner("Best regards,")),
    ]},
    {"delay": 4, "variants": [
        ("A", S_APPT, t4_inspection()),
        ("B", S_APPT, t5_checkin()),
        ("C", "", t6_oneliner()),
    ]},
]


def sequences():
    out = []
    for i, st in enumerate(STEPS, start=1):
        out.append({"seq_number": i, "seq_delay_details": {"delay_in_days": st["delay"]},
                    "seq_variants": [{"variant_label": lbl, "subject": subj, "email_body": body}
                                     for (lbl, subj, body) in st["variants"]]})
    return out

# ---- validation ----------------------------------------------------------------
def nested(s):
    depth, iss, i = 0, [], 0
    while i < len(s):
        if s[i:i+2] == "{{":
            c = s.find("}}", i)
            if c == -1: break
            i = c + 2; continue
        if s[i] == "{":
            depth += 1
            if depth > 1: iss.append(i)
            i += 1; continue
        if s[i] == "}":
            depth = max(0, depth - 1); i += 1; continue
        i += 1
    return iss

SPAM = {"free", "save", "guarantee", "guaranteed", "risk-free", "act now", "limited time",
        "click here", "cheap", "discount", "100%", "%", "$", "veteran", "veterans", "military"}

def check():
    problems = []
    for step in sequences():
        for v in step["seq_variants"]:
            tag = f"S{step['seq_number']}{v['variant_label']}"
            for nm, s in (("subject", v["subject"]), ("body", v["email_body"])):
                if nested(s): problems.append(f"{tag}.{nm}: NESTED spintax @ {nested(s)[:1]}")
                if "{{{" in s or "}}}" in s: problems.append(f"{tag}.{nm}: triple-brace")
                if s.count("{{") != s.count("}}"): problems.append(f"{tag}.{nm}: unbalanced double-brace")
            blob = (v["subject"] + " " + v["email_body"]).lower()
            for w in SPAM:
                if w in ("%", "$"):
                    if w in blob.replace("%sender-name%", "").replace("%sender-firstname%", ""):
                        problems.append(f"{tag}: stray '{w}'")
                    continue
                if re.search(r"\b" + re.escape(w) + r"\b", blob):
                    problems.append(f"{tag}: flagged '{w}'")
    return problems


def render(s, ind="restaurant", addr="Hartford", fn="John"):
    s = re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}", r"\1", s, flags=re.S)
    for var, val in (("informalIndustry", ind), ("informalAddress", addr)):
        s = re.sub(r"\{\{#if " + var + r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}", (r"\1" if val else r"\2"), s, flags=re.S)
        s = re.sub(r"\{\{#if " + var + r"\}\}(.*?)\{\{/if\}\}", (r"\1" if val else ""), s, flags=re.S)
    s = s.replace("{{first_name}}", fn).replace("{{informalIndustry}}", ind).replace("{{informalAddress}}", addr)
    s = s.replace("{{sl_day_of_week}}", "Monday").replace("{{sl_time_of_day}}", "afternoon")
    s = s.replace("%sender-name%", "Greg Tuers")
    while True:
        m = re.search(r"\{([^{}]*\|[^{}]*)\}", s)
        if not m: break
        s = s[:m.start()] + m.group(1).split("|")[0] + s[m.end():]
    s = s.replace("</div>", "\n").replace("<div>", "").replace("<br>", "\n").replace("&nbsp;", " ")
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
    nv = sum(len(s["seq_variants"]) for s in sequences())
    print(f"validating '{NAME}' — 4 steps / {nv} variants ...")
    if probs:
        print("VALIDATION FAILED:"); [print("  -", p) for p in probs]; sys.exit(1)
    print("VALIDATION PASSED: flat spintax, balanced braces, no 'free'/veteran/spam terms.\n")

    print("=" * 70, "\nPREVIEW — Seq 1 / Variant A (opener)")
    print("SUBJECT:", render(STEPS[0]["variants"][0][1])); print(render(STEPS[0]["variants"][0][2]))
    print("-" * 40, "\nPREVIEW — Seq 1 / Variant D (owner angle)")
    print("SUBJECT:", render(STEPS[0]["variants"][3][1])); print(render(STEPS[0]["variants"][3][2]))
    print("-" * 40, "\nPREVIEW — Seq 2 / Variant A (health-inspection bump)")
    print(render(STEPS[1]["variants"][0][2]))
    print("=" * 70)

    if "--deploy" in sys.argv:
        code, body = curl("POST", "/campaigns/create", {"name": NAME, "client_id": None})
        cid = json.loads(body)["id"]; time.sleep(3)
        s1, _ = curl("POST", f"/campaigns/{cid}/schedule", {
            "timezone": "America/New_York", "days_of_the_week": [1, 2, 3, 4, 5],
            "start_hour": "09:00", "end_hour": "17:00",
            "min_time_btw_emails": 40, "max_new_leads_per_day": 300}); time.sleep(3)
        s2, _ = curl("POST", f"/campaigns/{cid}/settings", {
            "track_settings": ["DONT_TRACK_EMAIL_OPEN", "DONT_TRACK_LINK_CLICK"],
            "stop_lead_settings": "REPLY_TO_AN_EMAIL", "send_as_plain_text": True,
            "follow_up_percentage": 40, "unsubscribe_text": ""}); time.sleep(3)
        sc, _ = curl("POST", f"/campaigns/{cid}/sequences", {"sequences": sequences()}); time.sleep(2)
        print(f"\ncreated cid={cid}  schedule={s1}  settings={s2}  sequences={sc}  {NAME}")
        json.dump({"id": cid, "name": NAME}, open("/tmp/seals_ct_id.json", "w"))
    else:
        print("\n(dry run -- pass --deploy to create)")
