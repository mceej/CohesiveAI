#!/usr/bin/env python3
"""Client-facing Draft Outreach Templates .docx for Rolling Suds - Manchester, NH
(Tim Richard) — Modern Edge / kevin@modernedge.io, Linear COH2-171318.
Filled-in previews, recipient = "John". Mirrors live Smartlead campaigns:
  3601257  Rolling Suds - Manchester (Tim Richard) - Commercial Businesses
  3601260  Rolling Suds - Manchester (Tim Richard) - RE/PM/HOA
"""
from docx import Document
from docx.shared import Pt, RGBColor

DOCS = "/Users/johncarlomorre/Desktop/Clode COHAI/documents"

MANCHESTER = {
    "file": f"{DOCS}/Rolling_Suds_Manchester_Draft_Outreach_Templates.docx",
    "brand": "Rolling Suds - Manchester",
    "sender_note": ("Emails send under the franchise's own inboxes, so the sender name fills in automatically. "
                    "Recommendation: send as “Tim Richard” (preview shows Tim). Reply notifications go to "
                    "tim.richard@rollingsuds.com."),
    "campaigns": [
        {"title": "Commercial Businesses  (Smartlead #3601257)",
         "offer": "Commercial power washing — building exteriors, storefronts, sidewalks, walkways, entrances, "
                  "and dumpster pads.",
         "targets": "Any commercial buildings across the Manchester / southern-NH area — Manchester, Nashua, Derry, "
                    "Londonderry, Salem, Windham, Hampstead, and the surrounding ZIPs.",
         "cadence": "Two emails over about nine days (Day 1, then a Day 9 check-in), with a light after-the-winter "
                    "seasonal angle. Several wording variations rotate automatically for deliverability.",
         "sample": "recipient = John · business type = auto body shop · area = Manchester",
         "emails": [
            {"when": "Email 1 — Day 1 (version A)", "subject": "power washing for your auto body shop",
             "body": ["Hi John - I was in the area and noticed your auto body shop.",
                      "We're a local power washing business that works with businesses around Manchester.",
                      "Can I send an estimate if this helps?",
                      "Best,", "Tim", "", "Tim Richard", "Rolling Suds - Manchester"]},
            {"when": "Email 1 — Day 1 (version C — winter angle, rotates in)", "subject": "Power washing",
             "body": ["Hi John - I was in the area and noticed your auto body shop.",
                      "We're a local power washing business that works with businesses around Manchester.",
                      "After a New England winter, building exteriors take a beating: salt and grime on the siding, "
                      "stained walkways, and buildup around the entrances and dumpster pads.",
                      "Can I send an estimate if this helps?",
                      "Thanks,", "Tim", "", "Tim Richard", "Rolling Suds - Manchester"]},
            {"when": "Email 2 — Day 9 (check-in)", "subject": "Manchester",
             "body": ["Hi John,",
                      "Wanted to check in, as I was in the area again.",
                      "I run a pressure washing business that works in the Manchester area.",
                      "We handle power washing along with building exteriors, sidewalks, and dumpster areas.",
                      "Let me know,", "Tim", "", "Tim Richard", "Rolling Suds - Manchester"]},
         ]},
        {"title": "Real Estate / Property Management / HOA  (Smartlead #3601260)",
         "offer": "Recurring power washing for building exteriors, siding, walkways, entrances, and common areas "
                  "across managed properties.",
         "targets": "Property management companies, HOAs, and multi-family / managed properties across the "
                    "Manchester / southern-NH area.",
         "cadence": "Two emails over about a week (Day 1, then a Day 7 follow-up), leaning on the recurring / "
                    "set-schedule angle. Several wording variations rotate automatically for deliverability.",
         "sample": "recipient = John · business type = property management company · area = Manchester",
         "emails": [
            {"when": "Email 1 — Day 1 (version A — property-manager angle)",
             "subject": "Exterior cleaning on the properties",
             "body": ["Hi John,",
                      "I wanted to reach out about the exterior cleaning on the properties you manage around "
                      "Manchester.",
                      "We handle power washing for HOAs, communities, and property managers on a set schedule, so "
                      "walkways, siding, and common areas stay clean through the year.",
                      "Would it be worth comparing against your current setup?",
                      "Best,", "Tim", "", "Tim Richard", "Rolling Suds - Manchester"]},
            {"when": "Email 1 — Day 1 (version C — recurring angle, rotates in)",
             "subject": "Recurring exterior cleaning",
             "body": ["Hi John,",
                      "Do you keep the exteriors on a regular wash schedule?",
                      "We handle recurring power washing across properties around Manchester, so siding, walkways, "
                      "and entrances stay clean through the year.",
                      "Want me to put together a seasonal cadence?",
                      "Thanks,", "Tim", "", "Tim Richard", "Rolling Suds - Manchester"]},
            {"when": "Email 2 — Day 7 (follow-up)", "subject": "Following up on the properties",
             "body": ["Hi John,",
                      "Wanted to check in on the exterior cleaning for the properties you manage.",
                      "I run a power washing business that works with communities and property managers around "
                      "Manchester.",
                      "Worth comparing against your current setup?",
                      "Let me know,", "Tim", "", "Tim Richard", "Rolling Suds - Manchester"]},
         ]},
    ],
}


def build(doc_cfg):
    doc = Document()
    style = doc.styles["Normal"]; style.font.name = "Calibri"; style.font.size = Pt(11)
    doc.add_paragraph(doc_cfg["brand"]).style = doc.styles["Title"]
    doc.add_paragraph("Draft Outreach Email Templates — for your review").runs[0].italic = True

    intro = doc.add_paragraph()
    intro.add_run("Below are the draft email sequences for your two campaigns — each a short series of emails sent "
                  "over a couple of weeks. ")
    intro.add_run("This is a filled-in preview with example values so you can see how a real email reads; the "
                  "recipient is shown as ")
    intro.add_run("“John”").bold = True
    intro.add_run(". In the live campaign the recipient's name, business type, and area fill in automatically, and "
                  "several wording variations rotate for deliverability. Please review and reply with any edits — "
                  "nothing goes out until you approve.")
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
    build(MANCHESTER)
