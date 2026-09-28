#!/usr/bin/env python3
"""Client-facing Draft Outreach Email Templates .docx for Higginbotham Insurance
(Linear COH2-170299). Filled-in preview with sample values; recipient = "John".
Mirrors the live Smartlead campaign 3510292 (one representative rendering per
step; the live campaign rotates multiple variations automatically)."""
from docx import Document
from docx.shared import Pt, RGBColor

OUT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents/Higginbotham_Insurance_Draft_Outreach_Templates.docx"

SIG = ["Best,", "David", "", "David Curry, CIC, CPIA", "Vice President", "Higginbotham Insurance"]

campaign = {
    "title": "Business Insurance",
    "offer": "Business insurance — we benchmark a company's current commercial "
             "coverage against the market to find lower premiums and better terms.",
    "targets": "Contractors, restaurants, and trucking companies with 5+ employees.",
    "area": "Georgia and Alabama.",
    "sample_industry": "contractor",
    "sample_location": "Atlanta",
    "emails": [
        {
            "when": "Email 1 — Day 1 (first email, starts the thread)",
            "subject": "your contractor business",
            "body": [
                "Hi John - I work with other businesses nearby and noticed your company.",
                "We're a local insurance agency that partners with other businesses nearby.",
                "How much are you paying for your current coverage right now? Good chance we can beat it.",
                *SIG,
            ],
        },
        {
            "when": "Email 2 — Day 6 (follow-up in the same email thread)",
            "body": [
                "Hi John,",
                "Want me to send over a quick quote for your business coverage?",
                "Takes a minute on my end - just need your renewal date and current carrier.",
                *SIG,
            ],
        },
        {
            "when": "Email 3 — Day 11 (new thread, different angle)",
            "subject": "your contractor in Atlanta area",
            "body": [
                "Hi John -",
                "When's your next renewal? Good window to shop rates.",
                "We've helped other contractor businesses tighten coverage and lower premiums.",
                "Want me to pull a quick comparison?",
                *SIG,
            ],
        },
        {
            "when": "Email 4 — Day 16 (follow-up in the same email thread)",
            "body": [
                "Hi John,",
                "Should I send over a quick quote for your business coverage? Takes a few minutes on my end.",
                "If now's not the right time, just let me know and I'll circle back closer to your renewal.",
                *SIG,
            ],
        },
    ],
}


def build():
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    title = doc.add_paragraph("Higginbotham Insurance")
    title.style = doc.styles["Title"]
    sub = doc.add_paragraph("Draft Outreach Email Templates — for your review")
    sub.runs[0].italic = True

    intro = doc.add_paragraph()
    intro.add_run(
        "Below is the draft email sequence for your outreach campaign — a short "
        "series of emails sent over a few weeks, with the later ones following up "
        "in the same thread. ")
    intro.add_run(
        "This is a filled-in preview: the personalization is shown with example "
        "values so you can see how a real email reads. The recipient is shown as ")
    intro.add_run("“John”").bold = True
    intro.add_run(
        ", the business type as “contractor,” and the location as "
        "“Atlanta.” In the live campaign these fill in automatically for "
        "each recipient (their name, business type, and city). The system also "
        "rotates several wording variations of each email to protect deliverability. "
        "Please review and reply with any edits — nothing goes out until you approve.")

    h = doc.add_heading(f"Campaign: {campaign['title']}", level=1)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    doc.add_paragraph(f"What you offer: {campaign['offer']}")
    doc.add_paragraph(f"Who it targets: {campaign['targets']}")
    doc.add_paragraph(f"Service area: {campaign['area']}")
    sv = doc.add_paragraph()
    sv.add_run("Sample values used in this preview: ").bold = True
    sv.add_run(f"recipient = John · business type = {campaign['sample_industry']} "
               f"· location = {campaign['sample_location']}")

    for email in campaign["emails"]:
        doc.add_heading(email["when"], level=2)
        if email.get("subject"):
            sp = doc.add_paragraph()
            sp.add_run("Subject: ").bold = True
            sp.add_run(email["subject"])
        else:
            sp = doc.add_paragraph()
            sp.add_run("Subject: ").bold = True
            sp.add_run("(no subject — sends as a reply on the previous email)").italic = True
        mp = doc.add_paragraph()
        mp.add_run("Message:").bold = True
        for line in email["body"]:
            doc.add_paragraph(line)

    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    build()
