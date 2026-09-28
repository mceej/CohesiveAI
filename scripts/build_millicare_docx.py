#!/usr/bin/env python3
"""Client-facing Draft Outreach Templates .docx for MilliCare of SF Bay Area
(David Copeland) — Linear COH2-170659. Filled-in preview, recipient = "John".
Mirrors live Smartlead campaigns 3513888 (Financial Firms) + 3513889 (Floor Cleaning)."""
from docx import Document
from docx.shared import Pt, RGBColor

OUT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents/MilliCare_SF_Bay_Area_Draft_Outreach_Templates.docx"
SIG = ["Best,", "David", "", "David Copeland", "MilliCare of SF Bay Area"]

CAMPAIGNS = [
    {"title": "Financial Firms",
     "offer": "Commercial floor & carpet care — keeping office carpet, hard floors, and client-facing areas "
              "looking sharp on a recurring schedule.",
     "targets": "Financial firms and corporate offices — corporate HQs, venture capital, private equity, "
                "and investment banks.",
     "sample": "recipient = John · business type = investment firm  (no city shown — per your note that "
               "naming the city sounds off for financial firms)",
     "emails": [
        {"when": "Email 1 — Day 1", "subject": "Floor care?",
         "body": ["Hi John - I came across your firm while looking into financial offices around the Bay Area.",
                  "For offices like yours, the lobby carpet, the hard floors, and the client-facing areas are "
                  "usually what start to show wear first.",
                  "I run floor and carpet care here in the Bay Area. Want me to send a short overview of how we "
                  "keep professional offices looking sharp?", *SIG]},
        {"when": "Email 2 — Day 9", "subject": "Right floor-care contact?",
         "body": ["Hi John,",
                  "Are you the right person for floor and carpet care, or is there an office or facilities "
                  "manager I should loop in?",
                  "Either way, I'm glad to send over a quick overview.", *SIG]},
        {"when": "Email 3 — Day 13", "subject": "Office floor care",
         "body": ["Hi John,",
                  "How is floor and carpet care handled across your office today?",
                  "Most firms we work with deal with steady wear in lobbies, client-facing areas, and conference "
                  "rooms — the spaces that shape a first impression.",
                  "If helpful, I can send a short overview of how other offices keep it consistent.", *SIG]},
        {"when": "Email 4 — Day 21", "subject": "Floors holding up?",
         "body": ["Hi John,",
                  "How are floor and common-area issues usually handled at your office?",
                  "Would it be worth me sending a quick overview of how we can help?", *SIG]},
     ]},
    {"title": "Floor Cleaning (all other commercial)",
     "offer": "Commercial floor & carpet care — carpet, tile/grout, and hard-floor maintenance for high-traffic "
              "commercial spaces.",
     "targets": "All other commercial businesses across the SF Bay Area.",
     "sample": "recipient = John · business type = fitness studio · location = Oakland",
     "emails": [
        {"when": "Email 1 — Day 1", "subject": "Floor care?",
         "body": ["Hi John - found your business while looking into fitness studio businesses around Oakland.",
                  "Most spaces deal with the same things: carpet spots in entries and hallways, tile and grout "
                  "buildup, and high-traffic areas that wear down the look of the place.",
                  "I run floor and carpet care here in the Bay Area. Want me to send a short overview of how we "
                  "keep places looking sharp?", *SIG]},
        {"when": "Email 2 — Day 9", "subject": "Right floor-care contact?",
         "body": ["Hi John,",
                  "Are you the right person for floor and carpet care, or is there a facilities or office "
                  "manager I should loop in?",
                  "Either way, I'm glad to send over a quick overview.", *SIG]},
        {"when": "Email 3 — Day 13", "subject": "Floor maintenance?",
         "body": ["Hi John,",
                  "How is floor and carpet care handled across your fitness studio business today?",
                  "Most places we work with see ongoing wear in high-traffic areas: entries, hallways, "
                  "restrooms, and the carpet and hard floors that take the brunt of it.",
                  "If helpful, I can send a short overview of how others keep it manageable.", *SIG]},
        {"when": "Email 4 — Day 21", "subject": "Floors holding up?",
         "body": ["Hi John,",
                  "How are floor and common-area issues usually handled at your place today?",
                  "Would it be worth me sending a quick overview of how we can help?", *SIG]},
     ]},
]


def build():
    doc = Document()
    style = doc.styles["Normal"]; style.font.name = "Calibri"; style.font.size = Pt(11)
    doc.add_paragraph("MilliCare of SF Bay Area").style = doc.styles["Title"]
    doc.add_paragraph("Draft Outreach Email Templates — for your review").runs[0].italic = True

    intro = doc.add_paragraph()
    intro.add_run("Below are the draft email sequences for your two campaigns — each a short series of emails "
                  "sent over a few weeks. ")
    intro.add_run("This is a filled-in preview with example values so you can see how a real email reads; the "
                  "recipient is shown as ")
    intro.add_run("“John”").bold = True
    intro.add_run(". In the live campaigns the recipient's name (and, for the general campaign, their business "
                  "type and city) fill in automatically, and several wording variations rotate for "
                  "deliverability. Please review and reply with any edits — nothing goes out until you approve.")

    for camp in CAMPAIGNS:
        h = doc.add_heading(f"Campaign: {camp['title']}", level=1)
        for r in h.runs:
            r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        doc.add_paragraph(f"What you offer: {camp['offer']}")
        doc.add_paragraph(f"Who it targets: {camp['targets']}")
        sv = doc.add_paragraph(); sv.add_run("Sample values used in this preview: ").bold = True
        sv.add_run(camp["sample"])
        for e in camp["emails"]:
            doc.add_heading(e["when"], level=2)
            sp = doc.add_paragraph(); sp.add_run("Subject: ").bold = True; sp.add_run(e["subject"])
            mp = doc.add_paragraph(); mp.add_run("Message:").bold = True
            for line in e["body"]:
                doc.add_paragraph(line)

    doc.save(OUT); print("wrote", OUT)


if __name__ == "__main__":
    build()
