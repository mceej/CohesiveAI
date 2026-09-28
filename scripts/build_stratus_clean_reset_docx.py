#!/usr/bin/env python3
"""Client-facing outreach templates .docx for Stratus Clean (Steve Turner), for approval.

Built per COH2-176377 - the campaigns are paused until Steve approves the templates.
Renders straight from the LIVE sequences of the two ModernEdge Reset campaigns, so the
preview matches exactly what will send:
  3863615  [ModernEdge Reset Strong Commercial Industries] Stratus Clean (Steve Turner)
  3863616  [ModernEdge Reset Other Commercial Industries] Stratus Clean (Steve Turner)

Source JSON is a snapshot of GET /campaigns/{id}/sequences, saved under
documents/_sources/. Re-pull it before rebuilding if the copy changes.

The signature is rendered as a placeholder on purpose: most of the mailboxes on these
campaigns do not send as Steve Turner, so the preview must not claim they do.
"""
import html
import json
import re
import sys

from docx import Document
from docx.shared import Pt, RGBColor

ROOT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents"
SRC = f"{ROOT}/_sources"
OUT = f"{ROOT}/Stratus_Clean_Outreach_Templates_for_Approval.docx"

CAMPAIGNS = [
    ("3863615", "Campaign 1 — Core commercial industries"),
    ("3863616", "Campaign 2 — Other commercial industries"),
]

EX = {
    "first_name": "John",
    "informalIndustry": "office",
    "informalAddress": "Frederick",
    "sl_day_of_week": "Tuesday",
}
SENDER_FIRST = "[Sender first name]"
SENDER_FULL = "[Sender full name]"

NAVY = RGBColor(0x1F, 0x38, 0x64)
SIGN_OFF = re.compile(r"^[A-Za-z ]{2,20},$")

IF_BLOCK = re.compile(
    r"\{\{#if ([^}]*)\}\}"
    r"((?:(?!\{\{#if)(?!\{\{/if\}\})(?!\{\{else\}\}).)*)"
    r"(?:\{\{else\}\}((?:(?!\{\{#if)(?!\{\{/if\}\}).)*))?"
    r"\{\{/if\}\}",
    re.S,
)


def resolve_ifs(s):
    """Resolve innermost {{#if}} blocks first, always taking the filled-in branch."""
    prev = None
    while prev != s:
        prev = s
        s = IF_BLOCK.sub(lambda m: m.group(2), s)
    return s


def render(raw):
    s = resolve_ifs(raw or "")
    for k, v in EX.items():
        s = s.replace("{{%s}}" % k, v)
    s = s.replace("%sender-firstname%", SENDER_FIRST).replace("%sender-name%", SENDER_FULL)
    s = re.sub(r"\{([^{}]*)\}", lambda m: m.group(1).split("|")[0], s)
    s = re.sub(r"</div>\s*<div>", "\n", s)
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s).replace("\xa0", " ")
    lines = [x.strip() for x in s.split("\n") if x.strip()]
    leftovers = re.findall(r"[{}%]|#if|/if", "\n".join(lines))
    if leftovers:
        sys.exit(f"unrendered template syntax {leftovers!r} in:\n{raw}")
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


doc = Document()
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)

doc.add_paragraph("Stratus Clean", style="Title")
doc.add_paragraph().add_run("Outreach Email Templates — for your review").italic = True

intro = doc.add_paragraph()
intro.add_run("Here are the emails for your two outreach campaigns. ")
intro.add_run("Sending is paused, and nothing goes out until you approve.").bold = True
intro.add_run(
    " Each email below is a filled-in preview using example details, so you can read it "
    "the way a prospect would. In the live campaign, the recipient's name, business type "
    "and area fill in automatically, and a few small wording variations rotate so the "
    "emails don't all look identical."
)

labelled(doc, "Example details used in this preview: ",
         "recipient = John · business type = office · area = Frederick")
labelled(doc, "Signature: ",
         "shown as [Sender first name] / [Sender full name] — the name of the person the "
         "email is sent from, followed by Stratus Clean.")

first = json.load(open(f"{SRC}/live_st_{CAMPAIGNS[0][0]}.json"))
days = day_labels(sorted(first, key=lambda x: x["seq_number"]))
schedule = ", ".join(f"Day {d}" for d in days.values())
labelled(doc, "How it runs: ",
         f"{len(days)} emails over about three weeks ({schedule}). Each email has three "
         "versions (A, B and C); every prospect receives one version of each. The first "
         "and third emails start a new conversation with their own subject line; the "
         "second and fourth are sent as replies in the same thread.")
labelled(doc, "What we need from you: ",
         "a reply saying the templates are approved, or any wording you'd like changed. "
         "Notes against a specific email (for example “Campaign 1, Email 2, Version B”) "
         "are the quickest for us to act on.")

for cid, title in CAMPAIGNS:
    steps = sorted(json.load(open(f"{SRC}/live_st_{cid}.json")), key=lambda x: x["seq_number"])
    days = day_labels(steps)
    doc.add_page_break()
    heading(doc, title, 1)
    for s in steps:
        n = s["seq_number"]
        heading(doc, f"Email {n} — Day {days[n]}", 2)
        for v in s["sequence_variants"]:
            heading(doc, f"Version {v['variant_label']}", 3)
            subject = render(v["subject"])[0] if v.get("subject") else \
                "(no new subject — sent as a reply in the same thread)"
            labelled(doc, "Subject: ", subject)
            doc.add_paragraph().add_run("Message:").bold = True
            body = render(v["email_body"])
            sign_off = max((i for i, ln in enumerate(body) if SIGN_OFF.match(ln)), default=len(body))
            for i, line in enumerate(body):
                p = doc.add_paragraph(line)
                p.paragraph_format.space_after = Pt(0 if i >= sign_off else 8)
                if i >= sign_off and i + 1 == len(body):
                    p.paragraph_format.space_after = Pt(14)

doc.save(OUT)
print("wrote", OUT)
