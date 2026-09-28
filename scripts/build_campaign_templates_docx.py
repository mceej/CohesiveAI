#!/usr/bin/env python3
"""Render one or more Smartlead campaigns into a client-facing .docx of email templates.

Generic version of build_stratus_clean_reset_docx.py — same layout and renderer, but
driven by a JOBS table so it can be reused for any client.

Source JSON is a snapshot of GET /campaigns/{id}/sequences saved under
documents/_sources/seq_<id>.json. Re-pull before rebuilding if the copy changes.

Usage:  python3 scripts/build_campaign_templates_docx.py <job-key>
"""
import html
import json
import re
import sys

from docx import Document
from docx.shared import Pt, RGBColor

ROOT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents"
SRC = f"{ROOT}/_sources"
NAVY = RGBColor(0x1F, 0x38, 0x64)
GREY = RGBColor(0x60, 0x66, 0x70)
SIGN_OFF = re.compile(r"^[A-Za-z ]{2,20},$")
# Client-facing names for merge fields shown in the "example details" line.
FIELD_LABELS = {"first_name": "recipient", "informalIndustry": "business type",
                "informalAddress": "town"}
# Rotations that are only greetings or sign-offs are left out of the alternates list.
TRIVIAL = {"hi", "hey", "hello", "hi there", "hey there", "hello there", "happy tuesday",
           "good morning", "best", "thanks", "kind regards", "best regards", "let me know",
           "appreciate it", "cheers", "regards"}

JOBS = {
    "rs_manchester": {
        "out": f"{ROOT}/Rolling_Suds_Manchester_Email_Templates_for_Review_Revised.docx",
        "title": "Rolling Suds of Manchester",
        "subtitle": "Email Templates — for your review",
        "campaigns": [
            ("3863612", "Campaign 1 — Commercial businesses"),
            ("3863613", "Campaign 2 — Other commercial businesses"),
            ("3802483", "Campaign 3 — Property management, real estate & HOA"),
        ],
        "example": {"first_name": "Chris", "informalIndustry": "warehouse",
                    "informalAddress": "Manchester"},
        "sender": "[Sender first name]",
        "sender_full": "[Sender full name]",
        "show_alternates": True,
        "intro": [
            ("Here are the emails for your campaigns, written out the way a prospect reads them. ",
             False),
            ("All sending is paused, and nothing goes back out until you approve.", True),
            (" Each email below uses example details so you can read it in full; in the live "
             "campaign the recipient's name, business type and town fill in automatically, and a "
             "few wording variations rotate so the emails don't all look identical.", False),
        ],
    },
    "rs_central_ri": {
        # 09/22 rebuild: copy corrected per Guy's 09/19 note (COH2-177086). The 09/11 and
        # 09/19 docs carried the false "NFPA 96 certified" wording and must not be reused.
        "out": f"{ROOT}/Rolling_Suds_Central_RI_Hood_Vent_Templates_Revised.docx",
        "title": "Rolling Suds of Central Rhode Island",
        "subtitle": "Hood Vent Cleaning Email Templates — current version",
        "campaigns": [("3645170", "Hood Vent Cleaning")],
        "example": {"first_name": "Chris", "informalIndustry": "restaurant",
                    "informalAddress": "Warwick"},
        "sender": "[Sender first name]",
        "sender_full": "[Sender full name]",
        "show_alternates": True,
        "intro": [
            ("These are the hood vent cleaning emails as they are going out now, written the "
             "way a restaurant owner reads them. ", False),
            ("Every mention of certification uses your wording: “We are MFS certified to NFPA "
             "Code 96 standards.”", True),
            (" In the live campaign the recipient's name, business type and town fill in "
             "automatically. Under each email you'll also see the other wording that rotates "
             "in, so you can see everything a prospect could receive.", False),
        ],
    },
    "stratus_clean": {
        "out": f"{ROOT}/Stratus_Clean_Outreach_Templates_for_Approval_Revised.docx",
        "title": "Stratus Clean",
        "subtitle": "Outreach Email Templates — for your review",
        "campaigns": [
            ("3863615", "Campaign 1 — Core commercial industries"),
            ("3863616", "Campaign 2 — Other commercial industries"),
        ],
        "example": {"first_name": "John", "informalIndustry": "office",
                    "informalAddress": "Frederick"},
        "sender": "[Sender first name]",
        "sender_full": "[Sender full name]",
        "show_alternates": True,
        "intro": [
            ("Here are the emails for your two outreach campaigns, written out the way a "
             "prospect reads them. ", False),
            ("Sending is paused, and nothing goes out until you approve.", True),
            (" In the live campaigns the recipient's name, business type and town fill in "
             "automatically. Under each email you'll also see the other wording that rotates "
             "in, so you're approving everything a prospect could receive.", False),
        ],
    },
    "masters_of_clean": {
        "out": f"{ROOT}/Masters_of_Clean_Revised_Email_Templates_for_Approval.docx",
        "title": "Masters of Clean",
        "subtitle": "Revised Email Templates — for your approval",
        "campaigns": [
            ("2342632", "Campaign 1 — Light commercial (Rhode Island)",
             {"informalIndustry": "office"}),
            ("2342656", "Campaign 2 — Real estate & property management (Rhode Island)",
             {"informalIndustry": "property management company"}),
        ],
        "example": {"first_name": "Andrew", "informalIndustry": "office",
                    "informalAddress": "Middletown"},
        "sender": "[Sender first name]",
        "sender_full": "[Sender full name]",
        "show_alternates": True,
        "intro": [
            ("Here are the revised emails for your Light Commercial and Real Estate/PM "
             "campaigns, written out the way a prospect reads them. ", False),
            ("Both campaigns are paused, and nothing goes out until you approve.", True),
            (" Every first email now says up front that we're Masters of Clean, a commercial "
             "cleaning company, and asks whether they'd like our price, so nobody reads it as "
             "us asking them for a quote. In the live campaigns the recipient's name, business "
             "type and town fill in automatically. Under each email you'll also see the other "
             "wording that rotates in, so you're approving everything a prospect could receive.",
             False),
        ],
    },
    "parking_systems_dealers": {
        "out": f"{ROOT}/Parking_Systems_Car_Dealership_Email_Templates.docx",
        "title": "Parking Systems",
        "subtitle": "Car Dealership Email Templates — for your review",
        "campaigns": [("3869163", "Car dealerships")],
        "example": {"first_name": "Mike"},
        "sender": "[Sender first name]",
        "sender_full": "[Sender full name]",
        "show_alternates": True,
        "intro": [
            ("Here are the emails for the new car dealership campaign, written out the way a "
             "dealership reads them. ", False),
            ("Nothing sends until you approve.", True),
            (" As you asked on our call, none of them open with “I drove by your lot”, since "
             "you can't tell from the street whether a dealer has a parking problem. They lead "
             "with inventory overflow, loaner and staff parking, and making money from idle "
             "space. Under each email you'll also see the other wording that rotates in.",
             False),
        ],
    },
}

IF_BLOCK = re.compile(
    r"\{\{#if ([^}]*)\}\}"
    r"((?:(?!\{\{#if)(?!\{\{/if\}\})(?!\{\{else\}\}).)*)"
    r"(?:\{\{else\}\}((?:(?!\{\{#if)(?!\{\{/if\}\}).)*))?"
    r"\{\{/if\}\}",
    re.S,
)


def resolve_ifs(s):
    prev = None
    while prev != s:
        prev = s
        s = IF_BLOCK.sub(lambda m: m.group(2), s)
    return s


def fill(raw, ex):
    s = resolve_ifs(raw or "")
    for k, v in ex.items():
        s = s.replace("{{%s}}" % k, v)
    return s.replace("{{sl_time_of_day}}", "morning").replace("{{sl_day_of_week}}", "Tuesday")


def alternates(raw, ex):
    """Spintax groups that rotate real wording (not just greetings or sign-offs)."""
    s = html.unescape(re.sub(r"<[^>]+>", " ", fill(raw, ex))).replace("\xa0", " ")
    out = []
    for g in re.findall(r"\{([^{}]*\|[^{}]*)\}", s):
        opts = [re.sub(r"\s+", " ", o).strip() for o in g.split("|")]
        if all(o.lower().strip(" ,.!-") in TRIVIAL for o in opts):
            continue
        # The same phone number in different formats isn't a wording change.
        if len({re.sub(r"\D", "", o) for o in opts}) == 1 and re.sub(r"\D", "", opts[0]):
            continue
        out.append(opts)
    return out


def render(raw, ex, sender, sender_full=None):
    s = fill(raw, ex)
    s = s.replace("%sender-firstname%", sender).replace("%sender-name%", sender_full or sender)
    s = re.sub(r"\{([^{}]*)\}", lambda m: m.group(1).split("|")[0], s)
    s = re.sub(r"</div>\s*<div[^>]*>", "\n", s)
    s = re.sub(r"<br[^>]*>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    lines = [x.strip() for x in s.split("\n") if x.strip()]
    left = re.findall(r"[{}%]|#if|/if", "\n".join(lines))
    if left:
        sys.exit(f"unrendered template syntax {left!r} in:\n{raw}")
    return lines


def day_labels(steps):
    day, out = 1, {}
    for i, s in enumerate(steps):
        if i:
            day += int(s["seq_delay_details"].get("delayInDays") or 0)
        out[s["seq_number"]] = day
    return out


def heading(doc, text, level):
    h = doc.add_heading(text, level=level)
    for r in h.runs:
        r.font.color.rgb = NAVY
    return h


def labelled(doc, label, text):
    p = doc.add_paragraph()
    p.add_run(label).bold = True
    p.add_run(text)
    return p


def build(job):
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    doc.add_paragraph(job["title"], style="Title")
    doc.add_paragraph().add_run(job["subtitle"]).italic = True

    intro = doc.add_paragraph()
    for text, bold in job["intro"]:
        intro.add_run(text).bold = bold

    ex = job["example"]
    sender_full = job.get("sender_full")
    labelled(doc, "Example details used in this preview: ",
             " · ".join(f"{FIELD_LABELS.get(k, k)} = {v}" for k, v in ex.items()))
    shown = f"{job['sender']} / {sender_full}" if sender_full else job["sender"]
    labelled(doc, "Signature: ",
             f"shown as {shown} — the name of the person the email is sent from.")
    ref = "Campaign 1, Email 2, Version B" if len(job["campaigns"]) > 1 else "Email 2, Version B"
    labelled(doc, "What we need from you: ",
             "a reply saying the templates are approved, or any wording you'd like changed. "
             f"Notes against a specific email (for example “{ref}”) "
             "are the quickest for us to act on.")

    for cid, label, *override in job["campaigns"]:
        # A campaign can override the example details, e.g. a business type that suits it.
        ex = {**job["example"], **(override[0] if override else {})}
        steps = sorted(json.load(open(f"{SRC}/seq_{cid}.json")),
                       key=lambda x: x["seq_number"])
        days = day_labels(steps)
        doc.add_page_break()
        heading(doc, label, 1)
        for s in steps:
            n = s["seq_number"]
            heading(doc, f"Email {n} — Day {days[n]}", 2)
            for v in s["sequence_variants"]:
                heading(doc, f"Version {v['variant_label']}", 3)
                subject = render(v["subject"], ex, job["sender"])[0] if v.get("subject") else \
                    "(no new subject — sent as a reply in the same thread)"
                labelled(doc, "Subject: ", subject)
                doc.add_paragraph().add_run("Message:").bold = True
                body = render(v["email_body"], ex, job["sender"], sender_full)
                sign = max((i for i, ln in enumerate(body) if SIGN_OFF.match(ln)),
                           default=len(body))
                for i, line in enumerate(body):
                    p = doc.add_paragraph(line)
                    p.paragraph_format.space_after = Pt(0 if i >= sign else 8)
                    if i >= sign and i + 1 == len(body):
                        p.paragraph_format.space_after = Pt(14)
                if job.get("show_alternates"):
                    alts = [("Subject", o) for o in alternates(v.get("subject"), ex)] + \
                           [("", o) for o in alternates(v["email_body"], ex)]
                    if alts:
                        p = doc.add_paragraph()
                        r = p.add_run("Other wording that rotates into this email:")
                        r.italic, r.font.size, r.font.color.rgb = True, Pt(9.5), GREY
                        p.paragraph_format.space_after = Pt(2)
                        for kind, opts in alts:
                            line = " · ".join(f"“{o}”" for o in opts)
                            p = doc.add_paragraph(style="List Bullet")
                            r = p.add_run(f"{kind}: {line}" if kind else line)
                            r.font.size, r.font.color.rgb = Pt(9.5), GREY
                            p.paragraph_format.space_after = Pt(0)
                        p.paragraph_format.space_after = Pt(14)

    doc.save(job["out"])
    print("wrote", job["out"])


if __name__ == "__main__":
    key = sys.argv[1] if len(sys.argv) > 1 else None
    for k in ([key] if key else JOBS):
        build(JOBS[k])
