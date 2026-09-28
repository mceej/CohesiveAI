#!/usr/bin/env python3
"""Client-facing Draft Outreach Templates .docx for the two Rolling Suds whitelabel
franchises (Modern Edge / kevin@modernedge.io). Filled-in previews, recipient = "John".

Mirrors live Smartlead campaigns:
  Greensboro:
    3556506  Rolling Suds of Greensboro - Winston-Salem (Reeder) - Commercial Businesses
  Melbourne (split into two per the Rolling Suds program standard):
    3556549  Rolling Suds of Melbourne - Palm Bay (Maccarone) - Commercial Businesses
    3556551  Rolling Suds of Melbourne - Palm Bay (Maccarone) - RE/PM/HOA
"""
from docx import Document
from docx.shared import Pt, RGBColor

DOCS = "/Users/johncarlomorre/Desktop/Clode COHAI/documents"

# ============================================================ GREENSBORO (1 campaign)
GREENSBORO = {
    "file": f"{DOCS}/Rolling_Suds_Greensboro_Winston_Salem_Draft_Outreach_Templates.docx",
    "brand": "Rolling Suds of Greensboro - Winston-Salem",
    "sender_note": ("Emails send under the franchise's own inboxes, so the sender name fills in automatically. "
                    "Preview shows Amy Reeder; can also send as Mark Reeder (or both, split across inboxes) — "
                    "just let us know the preference."),
    "campaigns": [
        {"title": "Commercial Businesses  (Smartlead #3556506)",
         "offer": "Commercial power washing — building exteriors, storefronts, sidewalks, walkways, dumpster pads, "
                  "and concrete.",
         "targets": "All commercial businesses across the Triad — Greensboro, Winston-Salem, High Point, "
                    "Kernersville, Clemmons, Lewisville, and the surrounding ZIPs.",
         "cadence": "Two emails over about nine days (Day 1, then a Day 9 check-in). Several wording variations "
                    "rotate automatically for deliverability.",
         "sample": "recipient = John · business type = auto repair shop · area = Greensboro",
         "emails": [
            {"when": "Email 1 — Day 1 (version A)", "subject": "pressure washing for your auto repair shop",
             "body": ["Hi John - I was in the area and noticed your auto repair shop.",
                      "We're a local power washing business that works with others around Greensboro.",
                      "Can I send an estimate if this helps?",
                      "Best,", "Amy", "", "Amy Reeder", "Rolling Suds of Greensboro - Winston-Salem"]},
            {"when": "Email 1 — Day 1 (version B — rotates in)", "subject": "Pressure washing",
             "body": ["Hi John - I was in the area and noticed your auto repair shop.",
                      "We're a local power washing business that works with others around Greensboro.",
                      "We handle power washing along with building exteriors, sidewalks, and dumpster areas.",
                      "Can I send an estimate if this helps?",
                      "Thanks,", "Amy", "", "Amy Reeder", "Rolling Suds of Greensboro - Winston-Salem"]},
            {"when": "Email 2 — Day 9 (check-in)", "subject": "Greensboro",
             "body": ["Hi John,",
                      "Wanted to check in, as I was in the area again.",
                      "I run a pressure washing business that works in the Greensboro area.",
                      "We handle power washing along with building exteriors, sidewalks, and dumpster areas.",
                      "Let me know,", "Amy", "", "Amy Reeder", "Rolling Suds of Greensboro - Winston-Salem"]},
         ]},
    ],
}

# =========================================================== MELBOURNE (2 campaigns)
MELBOURNE = {
    "file": f"{DOCS}/Rolling_Suds_Melbourne_Palm_Bay_Draft_Outreach_Templates.docx",
    "brand": "Rolling Suds of Melbourne - Palm Bay",
    "sender_note": ("Sends under the franchise inboxes as Mike Maccarone (commercial sales rep), who takes the "
                    "hand-off on replies. Reply notifications can go to Michael.Maccarone@rollingsuds.com with "
                    "devin.hollenbaugh@rollingsuds.com cc'd."),
    "campaigns": [
        {"title": "Commercial Businesses  (Smartlead #3556549)",
         "offer": "Power washing, soft washing, window washing, gutter cleaning, and drone-assisted power washing "
                  "for building exteriors, roofs, siding, sidewalks, and entrances.",
         "targets": "Hotels, warehouses, self-storage facilities, and medical facilities / hospitals across the "
                    "Space Coast — Melbourne, Palm Bay, and the surrounding Brevard ZIPs.",
         "cadence": "Two emails over about a week (Day 1, then a Day 7 follow-up). Several wording variations rotate "
                    "automatically for deliverability.",
         "sample": "recipient = John · business type = hotel · area = Melbourne",
         "emails": [
            {"when": "Email 1 — Day 1 (version A)", "subject": "soft washing for your hotel",
             "body": ["Hi John - I was in the area and noticed your hotel.",
                      "We're a local power and soft washing business that works with businesses around Melbourne.",
                      "We handle power washing, soft washing, windows, and gutters, including drone-assisted washing "
                      "for the spots that are tough to reach.",
                      "Can I send an estimate if this helps?",
                      "Best,", "Mike", "", "Mike Maccarone", "Rolling Suds of Melbourne - Palm Bay"]},
            {"when": "Email 1 — Day 1 (version B — rotates in)", "subject": "Soft washing",
             "body": ["Hi John - I was in the area and noticed your hotel.",
                      "We're a local power and soft washing business that works with businesses around Melbourne.",
                      "Down here the humidity and salt air are rough on buildings: streaking on the roofs, mildew on "
                      "the siding, and grime on the sidewalks and entrances.",
                      "Can I send an estimate if this helps?",
                      "Thanks,", "Mike", "", "Mike Maccarone", "Rolling Suds of Melbourne - Palm Bay"]},
            {"when": "Email 2 — Day 7 (check-in)", "subject": "Melbourne",
             "body": ["Hi John,",
                      "Wanted to check in, as I'll be in the area again.",
                      "I run a power and soft washing business that works with businesses around Melbourne.",
                      "We handle power washing, soft washing, windows, and gutters, including drone-assisted washing "
                      "for the spots that are tough to reach.",
                      "Let me know,", "Mike", "", "Mike Maccarone", "Rolling Suds of Melbourne - Palm Bay"]},
         ]},
        {"title": "Real Estate / Property Management / HOA  (Smartlead #3556551)",
         "offer": "Recurring power washing, soft washing, window washing, gutter cleaning, and drone-assisted "
                  "washing for building exteriors, roofs, siding, breezeways, walkways, pool decks, and common "
                  "areas.",
         "targets": "Multi-family housing, property management companies, and HOA-management companies across the "
                    "Space Coast — Melbourne, Palm Bay, and the surrounding Brevard ZIPs.",
         "cadence": "Two emails over about a week (Day 1, then a Day 7 follow-up), leaning on the recurring / "
                    "set-schedule angle. Several wording variations rotate automatically for deliverability.",
         "sample": "recipient = John · business type = property management company · area = Melbourne",
         "emails": [
            {"when": "Email 1 — Day 1 (version A — property-manager angle)",
             "subject": "Exterior cleaning on the properties",
             "body": ["Hi John,",
                      "I wanted to reach out about the exterior cleaning on the properties you manage around "
                      "Melbourne.",
                      "We handle power and soft washing for HOAs, communities, and property managers on a set "
                      "schedule, so walkways, siding, breezeways, and common areas stay clean year-round.",
                      "Would it be worth comparing against your current setup?",
                      "Best,", "Mike", "", "Mike Maccarone", "Rolling Suds of Melbourne - Palm Bay"]},
            {"when": "Email 1 — Day 1 (version C — recurring angle, rotates in)",
             "subject": "Recurring exterior cleaning",
             "body": ["Hi John,",
                      "Do you keep the exteriors on a regular wash schedule?",
                      "We handle recurring power and soft washing across properties around Melbourne, so roofs, "
                      "siding, and walkways stay clean between seasons.",
                      "Want me to put together a seasonal cadence?",
                      "Thanks,", "Mike", "", "Mike Maccarone", "Rolling Suds of Melbourne - Palm Bay"]},
            {"when": "Email 2 — Day 7 (follow-up)", "subject": "Following up on the properties",
             "body": ["Hi John,",
                      "Wanted to check in on the exterior cleaning for the properties you manage.",
                      "I run a power and soft washing business that works with communities and property managers "
                      "around Melbourne.",
                      "Worth comparing against your current setup?",
                      "Let me know,", "Mike", "", "Mike Maccarone", "Rolling Suds of Melbourne - Palm Bay"]},
         ]},
    ],
}


def build(doc_cfg):
    doc = Document()
    style = doc.styles["Normal"]; style.font.name = "Calibri"; style.font.size = Pt(11)

    doc.add_paragraph(doc_cfg["brand"]).style = doc.styles["Title"]
    doc.add_paragraph("Draft Outreach Email Templates — for your review").runs[0].italic = True

    multi = len(doc_cfg["campaigns"]) > 1
    intro = doc.add_paragraph()
    intro.add_run(f"Below {'are the draft email sequences for your campaigns' if multi else 'is the draft email sequence for your campaign'} "
                  "— each a short series of emails sent over a couple of weeks. ")
    intro.add_run("This is a filled-in preview with example values so you can see how a real email reads; the "
                  "recipient is shown as ")
    intro.add_run("“John”").bold = True
    intro.add_run(". In the live campaign the recipient's name, business type, and area fill in automatically, "
                  "and several wording variations rotate for deliverability. Please review and reply with any "
                  "edits — nothing goes out until you approve.")
    sn = doc.add_paragraph(); sn.add_run("Sender: ").bold = True; sn.add_run(doc_cfg["sender_note"])

    for camp in doc_cfg["campaigns"]:
        h = doc.add_heading(f"Campaign: {camp['title']}", level=1)
        for r in h.runs:
            r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        doc.add_paragraph(f"What you offer: {camp['offer']}")
        doc.add_paragraph(f"Who it targets: {camp['targets']}")
        doc.add_paragraph(f"How it runs: {camp['cadence']}")
        sv = doc.add_paragraph(); sv.add_run("Sample values used in this preview: ").bold = True
        sv.add_run(camp["sample"])
        for e in camp["emails"]:
            doc.add_heading(e["when"], level=2)
            sp = doc.add_paragraph(); sp.add_run("Subject: ").bold = True; sp.add_run(e["subject"])
            mp = doc.add_paragraph(); mp.add_run("Message:").bold = True
            for line in e["body"]:
                doc.add_paragraph(line)

    doc.save(doc_cfg["file"]); print("wrote", doc_cfg["file"])


if __name__ == "__main__":
    for cfg in (GREENSBORO, MELBOURNE):
        build(cfg)
