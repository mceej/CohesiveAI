#!/usr/bin/env python3
"""Generate client-facing Draft Outreach Template .docx deliverables for two
onboarding tickets (Master Seal Craft COH2-169784, Parsippany's Best Pizza
COH2-170107). Variables are filled in with sample values; recipient = "John".
"""
from docx import Document
from docx.shared import Pt, RGBColor

OUT_DIR = "/Users/johncarlomorre/Desktop/Clode COHAI/documents"

# ---------------------------------------------------------------- rendering ---
def build(doc_meta, campaigns, filename):
    doc = Document()

    # base font
    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(11)

    title = doc.add_paragraph(doc_meta["customer"])
    title.style = doc.styles["Title"]

    sub = doc.add_paragraph("Draft Outreach Email Templates — for your review")
    sub.runs[0].italic = True

    intro = doc.add_paragraph()
    intro.add_run(
        "Below are the draft email sequences for your campaign(s). Each is a short "
        "series of follow-up emails sent over a few weeks in the same thread. "
    )
    intro.add_run(
        "This is a filled-in preview: the personalization is shown with example "
        "values so you can see how a real email reads. The recipient is shown as "
    )
    r = intro.add_run("“John”")
    r.bold = True
    intro.add_run(
        ", and the business type and location are samples. In the live campaign "
        "these fill in automatically for each recipient (their name, business type, "
        "and city). Please review and reply with any edits — nothing goes out until "
        "you approve."
    )

    for ci, camp in enumerate(campaigns, start=1):
        h = doc.add_heading(f"Campaign {ci}: {camp['title']}", level=1)
        for run in h.runs:
            run.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)

        doc.add_paragraph(f"What you offer: {camp['offer']}")
        doc.add_paragraph(f"Targets: {camp['targets']}")
        doc.add_paragraph(f"Service area: {camp['area']}")

        sv = doc.add_paragraph()
        sv.add_run("Sample values used in this preview: ").bold = True
        sv.add_run(
            f"recipient = John · business type = {camp['sample_industry']} · "
            f"location = {camp['sample_location']}"
        )

        for ei, email in enumerate(camp["emails"], start=1):
            doc.add_heading(f"Email {ei}", level=2)
            doc.add_paragraph(email["when"])
            if email.get("subject"):
                sp = doc.add_paragraph()
                sp.add_run("Subject: ").bold = True
                sp.add_run(email["subject"])
            mp = doc.add_paragraph()
            mp.add_run("Message:").bold = True
            for line in email["body"]:
                doc.add_paragraph(line)

    path = f"{OUT_DIR}/{filename}"
    doc.save(path)
    print("wrote", path)


# ============================================================ MASTER SEAL ===
# Sender: Joe G. (first name Joe). NO job title (fake name). Company signature.
# Geography: Nevada. Sample city: Reno.
MSC_SIG = ["Best regards,", "Joe", "Master Seal Craft"]

master_seal = [
    {
        "title": "Food Service & Kitchen-Based Businesses",
        "offer": "Replacement gaskets and door seals for commercial kitchen "
                 "and refrigeration equipment (walk-in coolers, freezers, "
                 "reach-ins, prep tables, ovens).",
        "targets": "Restaurants and mid-size/industrial kitchens, plus any "
                   "business with a commercial kitchen — schools, universities, "
                   "assisted living and senior living facilities, hotels, "
                   "banquet and event venues.",
        "area": "Nevada",
        "sample_industry": "restaurant",
        "sample_location": "Reno",
        "emails": [
            {
                "when": "Day 0 (first email)",
                "subject": "kitchen seals",
                "body": [
                    "Hi John,",
                    "I came across your restaurant while looking through kitchens "
                    "in the Reno area.",
                    "I'm with Master Seal Craft. We replace the gaskets and door "
                    "seals on commercial kitchen and refrigeration equipment, "
                    "including walk-in coolers, freezers, reach-ins, and prep "
                    "lines. Worn seals are easy to overlook, but they let cold air "
                    "escape, drive up energy costs, and can put you on the wrong "
                    "side of a health inspection.",
                    "Would it help if I put together a quick quote to replace any "
                    "worn gaskets in your kitchen?",
                    *MSC_SIG,
                ],
            },
            {
                "when": "Day 4 — follow-up in the same email thread",
                "body": [
                    "Hi John,",
                    "If any of your cooler or freezer doors are pulling shut "
                    "harder than they used to, or sweating around the edges, that "
                    "is usually the gasket starting to fail.",
                    "I would be glad to take a look and send over pricing to "
                    "replace them.",
                    *MSC_SIG,
                ],
            },
            {
                "when": "Day 10 — follow-up in the same email thread",
                "body": [
                    "Hi John,",
                    "Replacing worn seals is one of the lower-cost ways to bring a "
                    "walk-in or reach-in back to holding temperature, and it "
                    "usually pays for itself in energy savings over a season.",
                    "Want me to put together a quote for your kitchen equipment "
                    "based on your setup?",
                    *MSC_SIG,
                ],
            },
        ],
    },
    {
        "title": "Grocery Stores & Convenience Stores",
        "offer": "Replacement gaskets and door seals for refrigerated display "
                 "cases, walk-in coolers, and freezers.",
        "targets": "Supermarkets, grocery stores, convenience stores, wholesale "
                   "and warehouse clubs, delis, butcher shops, and gas-station "
                   "convenience stores.",
        "area": "Nevada",
        "sample_industry": "grocery store",
        "sample_location": "Reno",
        "emails": [
            {
                "when": "Day 0 (first email)",
                "subject": "cooler seals",
                "body": [
                    "Hi John,",
                    "I came across your store while looking through grocery and "
                    "convenience stores in the Reno area.",
                    "I'm with Master Seal Craft. We replace the gaskets and door "
                    "seals on refrigerated cases, walk-in coolers, and freezers. "
                    "When those seals wear out, cases lose temperature, frost up, "
                    "and run your compressors harder than they need to.",
                    "Would it help if I put together a quick quote to replace any "
                    "worn seals across your store?",
                    *MSC_SIG,
                ],
            },
            {
                "when": "Day 4 — follow-up in the same email thread",
                "body": [
                    "Hi John,",
                    "If you are seeing condensation on the glass, frost building "
                    "up inside a case, or doors that no longer seal cleanly, the "
                    "gasket is usually the cause.",
                    "I would be glad to take a look and send over pricing for your "
                    "store.",
                    *MSC_SIG,
                ],
            },
            {
                "when": "Day 10 — follow-up in the same email thread",
                "body": [
                    "Hi John,",
                    "New seals keep your refrigerated cases holding temperature "
                    "and cut down on the energy they waste, which adds up across a "
                    "full store of equipment.",
                    "Want me to put together a quote based on the cases and coolers "
                    "you are running?",
                    *MSC_SIG,
                ],
            },
        ],
    },
]

# ======================================================= PARSIPPANY PIZZA ===
# Sender: Gianluca Fernicola, Owner. Catering outreach, emphasize pizza.
# Geography: 7-mile radius from ZIP 07054 (Parsippany, NJ). Sample city: Parsippany.
PBP_SIG = ["Best regards,", "Gianluca Fernicola", "Owner, Parsippany's Best Pizza"]

parsippany = [
    {
        "title": "Commercial Catering Outreach — Offices, Meetings & Staff Lunches",
        "offer": "Catering for staff lunches, meetings, and events — known for "
                 "pizza, with full spreads available.",
        "targets": "Corporate offices, medical and dental offices, auto "
                   "dealerships, law offices, hair salons, barbershops, schools, "
                   "and other local businesses that regularly host meetings, "
                   "events, or staff lunches.",
        "area": "Within a 7-mile radius of ZIP code 07054 (Parsippany, NJ)",
        "sample_industry": "law office",
        "sample_location": "Parsippany",
        "emails": [
            {
                "when": "Day 0 (first email)",
                "subject": "office lunches",
                "body": [
                    "Hi John,",
                    "I came across your law office while looking through "
                    "businesses around Parsippany.",
                    "I'm Gianluca, the owner of Parsippany's Best Pizza. We cater "
                    "lunches and events for offices and local businesses in the "
                    "area. Pizza is what we are known for, but we also put "
                    "together full spreads for staff lunches, meetings, and team "
                    "events.",
                    "If you have anything coming up, I would be glad to put "
                    "together a quote or send over our catering menu. Want me to?",
                    *PBP_SIG,
                ],
            },
            {
                "when": "Day 4 — follow-up in the same email thread",
                "body": [
                    "Hi John,",
                    "For recurring staff lunches or client meetings, we can set "
                    "up a standing order so the food is one less thing to manage "
                    "on those days.",
                    "Happy to send over our catering menu and rough pricing if it "
                    "would help.",
                    *PBP_SIG,
                ],
            },
            {
                "when": "Day 10 — follow-up in the same email thread",
                "body": [
                    "Hi John,",
                    "Whether it is a team lunch, a training day, or an office "
                    "event, we can handle the food and have it delivered hot and "
                    "on time.",
                    "Want me to put together a quote for your next one?",
                    *PBP_SIG,
                ],
            },
        ],
    },
]

if __name__ == "__main__":
    build({"customer": "Master Seal Craft"}, master_seal,
          "Master_Seal_Craft_Draft_Outreach_Templates.docx")
    build({"customer": "Parsippany's Best Pizza"}, parsippany,
          "Parsippanys_Best_Pizza_Draft_Outreach_Templates.docx")
