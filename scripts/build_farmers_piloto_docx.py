#!/usr/bin/env python3
"""Client-side draft of the outreach sequence for Farmers Insurance (Ray Piloto) — COH2-172900.
Clean client view only: the email sequence, variables filled + spintax resolved (no {{tags}},
no {a|b} blocks, no campaign metadata/titles). Reflects the corrected copy — local Las Vegas
agency (Scottsdale removed), workers' comp / general liability, quote offer.
Filled-in example: recipient "Maria", business "restaurant", area "Las Vegas".
"""
from docx import Document
from docx.shared import Pt, RGBColor

OUT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents/Farmers_Piloto_Draft_Sequence.docx"
SIG = ["Best,", "Ray Piloto", "Agent, Farmers Insurance"]

EMAILS = [
    {"marker": "Email 1  ·  Day 1",
     "subject": "Insurance for your restaurant?",
     "body": [
        "Hi Maria,",
        "I was in Las Vegas recently and came across your restaurant online. I run a local insurance "
        "brokerage here that helps other restaurants with their coverage.",
        "It's always worth benchmarking your workers' comp and general liability — could I put together "
        "a few quotes so you can see how they compare to what you're paying now?",
     ]},
    {"marker": "Email 2  ·  Day 9  (same thread)",
     "subject": "(replies under Email 1 — no new subject)",
     "body": [
        "Hi Maria,",
        "Just checking in — I'm connecting with a few local businesses around Las Vegas this week. I run "
        "a local insurance agency that works with small businesses here.",
        "Open to reviewing your current coverage, or want me to send over a quick quote?",
     ]},
    {"marker": "Email 3  ·  Day 12",
     "subject": "Workers' comp & general liability",
     "body": [
        "Hi Maria,",
        "Circling back — I work with a lot of small businesses around Las Vegas on insurance, mostly "
        "workers' comp, general liability, and a few other essentials.",
        "Not sure how you're handling coverage right now, but I'd be glad to share how we approach it for "
        "other restaurants and send over a quick estimate.",
     ]},
    {"marker": "Email 4  ·  Day 20  (same thread)",
     "subject": "(replies under Email 1 — no new subject)",
     "body": [
        "Hi Maria,",
        "I'll leave it here so I'm not crowding your inbox. If it's ever helpful to compare your workers' "
        "comp or general liability, just reply and I'll put a few numbers together for your restaurant.",
     ]},
]


def build():
    doc = Document()
    n = doc.styles["Normal"]; n.font.name = "Calibri"; n.font.size = Pt(11)

    note = doc.add_paragraph()
    r = note.add_run("Filled-in preview — the recipient's name, business type, and area personalize "
                     "automatically per lead (shown here for a Las Vegas restaurant), and wording lightly "
                     "varies for deliverability.")
    r.italic = True; r.font.size = Pt(9.5); r.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    for e in EMAILS:
        doc.add_paragraph()
        m = doc.add_paragraph(); mr = m.add_run(e["marker"]); mr.bold = True
        mr.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        s = doc.add_paragraph(); s.add_run("Subject:  ").bold = True; s.add_run(e["subject"])
        doc.add_paragraph()
        for line in e["body"]:
            doc.add_paragraph(line)
        doc.add_paragraph()
        for line in SIG:
            doc.add_paragraph(line)

    doc.save(OUT); print("wrote", OUT)


if __name__ == "__main__":
    build()
