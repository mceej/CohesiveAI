#!/usr/bin/env python3
"""Client-side draft of the outreach sequence for Rolling Suds of San Diego - La Jolla
(Jane Tann / Modern Edge). COH2-172500.

Clean client-view only: just the email sequence, variables filled in and spintax
resolved (no {{tags}}, no {a|b} blocks, no campaign metadata/titles). Based on the
proven live template — Rolling Suds of San Diego - Direct Commercial (Smartlead
3572312, 2.42% reply / 9 interested) — with the ticket's specifics folded in:
roof + solar cleaning, free assessment & proposal, drone as a secondary option for
buildings above 4 stories, locally owned - nationally backed.
"""
from docx import Document
from docx.shared import Pt, RGBColor

OUT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents/Rolling_Suds_San_Diego_La_Jolla_Draft_Sequence.docx"
BRAND = "Rolling Suds of San Diego – La Jolla"
PHONE = "(619) 848-9853"

# Filled-in example: recipient "Sarah", business type "hotel", area "La Jolla".
EMAILS = [
    {"marker": "Email 1  ·  Day 1",
     "subject": "exterior cleaning for your hotel",
     "body": [
        "Hi Sarah,",
        "who handles the exterior cleaning for your hotel — in-house, or a vendor?",
        "We offer professional power washing, soft washing, and window cleaning for businesses "
        "around La Jolla and San Diego, plus roof and solar panel cleaning. Happy to put together "
        "a free assessment and proposal.",
        "And for any spots that would normally need lifts or swing stages, ask about our commercial "
        "drone cleaning — a great option for buildings above four stories.",
        "Best,",
        "Jane",
        "Jane Tann",
        BRAND + "  ·  Locally owned, nationally backed",
        PHONE,
     ]},
    {"marker": "Email 2  ·  Day 5  (same thread)",
     "subject": "(replies under Email 1 — no new subject)",
     "body": [
        "Hi Sarah,",
        "following up on my note. Most of the buildings we take on were overdue, and the owners "
        "hadn't realized how much salt, grime, and mildew had built up out front.",
        "We can do it one-time or on a set schedule so it always looks sharp — happy to send over "
        "a free assessment and some numbers.",
        "Thanks,",
        "Jane",
        "Jane Tann",
        BRAND,
        PHONE,
     ]},
    {"marker": "Email 3  ·  Day 12  (same thread)",
     "subject": "(replies under Email 1 — no new subject)",
     "body": [
        "Hi Sarah,",
        "a clean exterior, sidewalk, and entry go a long way for first impressions — power washing, "
        "soft washing, windows, roof, and solar all make a real difference.",
        "Whether it's one building or several around San Diego, we can fit it to what you need. And "
        "for anything that would normally need lifts, just ask about drone cleaning.",
        "Happy to send a free assessment whenever works.",
        "Best,",
        "Jane",
        "Jane Tann",
        BRAND,
        PHONE,
     ]},
]


def build():
    doc = Document()
    n = doc.styles["Normal"]; n.font.name = "Calibri"; n.font.size = Pt(11)

    t = doc.add_paragraph(); r = t.add_run(BRAND); r.bold = True; r.font.size = Pt(18)
    r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    note = doc.add_paragraph()
    ni = note.add_run("Filled-in preview — the recipient's name, business type, and area personalize "
                      "automatically per lead, and wording lightly varies for deliverability.")
    ni.italic = True; ni.font.size = Pt(9.5); ni.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    for e in EMAILS:
        doc.add_paragraph()
        m = doc.add_paragraph(); mr = m.add_run(e["marker"]); mr.bold = True
        mr.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        s = doc.add_paragraph(); s.add_run("Subject:  ").bold = True; s.add_run(e["subject"])
        doc.add_paragraph()
        for line in e["body"]:
            doc.add_paragraph(line)

    doc.save(OUT); print("wrote", OUT)


if __name__ == "__main__":
    build()
