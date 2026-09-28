#!/usr/bin/env python3
"""Client-facing Draft Outreach Email Templates .docx for Orfila Vineyard &
Winery — events/venue outreach (Linear COH2-170724). Filled-in preview,
recipient = "John". Mirrors live Smartlead campaign 3510420."""
from docx import Document
from docx.shared import Pt, RGBColor

OUT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents/Orfila_Events_Venue_Draft_Outreach_Templates.docx"
SIG = ["Best,", "Allison", "", "Orfila Vineyard & Winery"]

emails = [
    {"when": "Email 1 — Day 1 (first email, starts the thread; deliberately no phone/links so it lands in the inbox)",
     "subject": "celebrations coming up",
     "body": [
        "Hi John - I'm Allison with Orfila Vineyard & Winery, an event space up in North County San Diego.",
        "We host company parties, team celebrations, holiday gatherings, and other get-togethers out on the grounds.",
        "Do you have anything coming up you'd want a space for?",
        *SIG]},
    {"when": "Email 2 — Day 3 (same-thread follow-up; delivers the Events Team contact, per Kevin's deliverability tip)",
     "body": [
        "Hi John,",
        "Forgot to add - you can reach our Events Team directly at 760.738.6501 or events@orfila.com to start planning.",
        "Happy to hold a date or walk you through the spaces whenever the timing's right.",
        *SIG]},
    {"when": "Email 3 — Day 8 (new thread, different angle)",
     "subject": "your next event",
     "body": [
        "Hi John -",
        "Whether it's a holiday party or a company milestone coming up, we've got the space - indoor and outdoor, with a relaxed setting and vineyard views.",
        "Want me to send over a few of our spaces?",
        *SIG]},
    {"when": "Email 4 — Day 13 (same-thread follow-up)",
     "body": [
        "Hi John,",
        "If a celebration is anywhere on the horizon, our Events Team can walk you through the spaces - 760.738.6501 or events@orfila.com.",
        "No rush at all - just reply and we'll take it from there.",
        *SIG]},
]


def build():
    doc = Document()
    style = doc.styles["Normal"]; style.font.name = "Calibri"; style.font.size = Pt(11)
    doc.add_paragraph("Orfila Vineyard & Winery").style = doc.styles["Title"]
    doc.add_paragraph("Draft Outreach Email Templates — Events / Venue (for your review)").runs[0].italic = True

    intro = doc.add_paragraph()
    intro.add_run("Below is the draft email sequence for the events/venue outreach to San Diego County businesses. ")
    intro.add_run("This is a filled-in preview with example values; the recipient is shown as ")
    intro.add_run("“John”").bold = True
    intro.add_run(". In the live campaign each recipient's name, business type, and city fill in automatically, and the "
                  "system rotates several wording variations per email for deliverability. ")
    intro.add_run("Note on the phone number/email: ").bold = True
    intro.add_run("the first email intentionally avoids phone numbers and links so it lands cleanly in the inbox; the "
                  "Events Team contact (760.738.6501 / events@orfila.com) is then delivered in the same-thread "
                  "follow-up — the approach Kevin described. Please review and reply with any edits.")

    h = doc.add_heading("Campaign: Events / Venue — San Diego County", level=1)
    for r in h.runs:
        r.font.color.rgb = RGBColor(0x4A, 0x14, 0x4A)
    doc.add_paragraph("Sender: Allison Guetschow (Allison, Orfila Vineyard & Winery)")
    doc.add_paragraph("What you offer: Event space at the Orfila winery in North County San Diego — company parties, "
                      "team celebrations, holiday gatherings, receptions, and private events (indoor + outdoor).")
    doc.add_paragraph("Who it targets: Medium-to-large businesses across San Diego County — real estate offices, "
                      "schools, destination management companies, event coordinators, and more.")
    doc.add_paragraph("Signature CTA: Contact our Events Team at 760.738.6501 or events@orfila.com to start planning.")
    sv = doc.add_paragraph(); sv.add_run("Sample values used in this preview: ").bold = True
    sv.add_run("recipient = John · business type = real estate office · location = San Diego")

    for e in emails:
        doc.add_heading(e["when"], level=2)
        sp = doc.add_paragraph(); sp.add_run("Subject: ").bold = True
        sp.add_run(e["subject"] if e.get("subject") else "(no subject — sends as a reply on the previous email)")
        if not e.get("subject"):
            sp.runs[-1].italic = True
        mp = doc.add_paragraph(); mp.add_run("Message:").bold = True
        for line in e["body"]:
            doc.add_paragraph(line)

    doc.save(OUT); print("wrote", OUT)


if __name__ == "__main__":
    build()
