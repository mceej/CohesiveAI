#!/usr/bin/env python3
"""EverSmith Brands FranDev — example outreach email copies (Linear COH2-170604).
Concise/direct copy, merge-tags filled with sample values (recipient = "John").
Covers both brands / all 8 campaigns. Mirrors live Smartlead campaigns:
  KG    3510551 / 3510553 / 3510555 / 3510556
  SEALS 3510659 / 3510660 / 3510661 / 3510662
"""
from docx import Document
from docx.shared import Pt, RGBColor

OUT = "/Users/johncarlomorre/Desktop/Clode COHAI/documents/EverSmith_FranDev_4_Categories_Example_Emails.docx"

KG_SIG = ["Best,", "Chelsea Hall", "Kitchen Guard — EverSmith Brands"]
SEALS_SIG = ["Best,", "Steve Griffith", "THE SEALS — EverSmith Brands"]
KG_INTRO = "I lead franchise development for Kitchen Guard (EverSmith Brands, backed by The Riverside Company)."
SEALS_INTRO = "I head up franchise development for THE SEALS (EverSmith Brands, backed by The Riverside Company)."
SEALS_VALUE = ("THE SEALS is mobile B2B kitchen maintenance — the refrigeration gaskets and door seals every "
               "commercial kitchen needs replaced on a cycle. Low cost to start, steady repeat work.")

KG_EMAILS = [
    {"cat": "Fire & Life Safety Services", "sig": KG_SIG,
     "subject": "a franchise that fits the work you already do",
     "sample": {"first_name": "John", "informalAddress": "Atlanta"},
     "body": [
        "Hi {{first_name}},",
        KG_INTRO + " You already run a fire protection and life safety business in {{informalAddress}}, so "
        "Kitchen Guard sells to the same code-driven buyers you know.",
        "It's fire-code-mandated commercial kitchen exhaust cleaning — essential, recurring, mobile, and low-overhead.",
        "A protected {{informalAddress}} territory is open. Worth a quick look at the model and the numbers?"]},
    {"cat": "Oil & Grease Services", "sig": KG_SIG,
     "subject": "a second route on the same accounts",
     "sample": {"first_name": "John", "informalAddress": "Houston"},
     "body": [
        "Hi {{first_name}},",
        KG_INTRO + " You already run grease and oil routes through commercial kitchens in {{informalAddress}}, "
        "so Kitchen Guard is a second route on the same accounts.",
        "It's fire-code-mandated exhaust cleaning, plus a filter-exchange program that adds recurring monthly revenue.",
        "A protected {{informalAddress}} territory is open. Worth 15 minutes to see if it fits?"]},
    {"cat": "B2B Facility-Service Providers (+ higher-ups in Facility Services)", "sig": KG_SIG,
     "subject": "a recurring-revenue brand on the accounts you already serve",
     "sample": {"first_name": "John", "informalAddress": "Charlotte"},
     "body": [
        "Hi {{first_name}},",
        KG_INTRO + " You already send crews into commercial buildings in {{informalAddress}}, which is the "
        "exact customer base our owners build on.",
        "Kitchen Guard is fire-code-mandated kitchen exhaust cleaning, and many owners pair it with our sister "
        "brand, THE SEALS (refrigeration gaskets), for two recurring revenue streams on the same routes.",
        "A protected {{informalAddress}} territory is open. Want me to send the model and the numbers?"]},
    {"cat": "Restaurant & Hospitality Operators", "sig": KG_SIG,
     "subject": "you already know this problem",
     "sample": {"first_name": "John", "informalIndustry": "restaurant", "informalAddress": "Nashville"},
     "body": [
        "Hi {{first_name}},",
        KG_INTRO + " Running a {{informalIndustry}}, you already know what an overdue hood or a failed cooler "
        "gasket costs.",
        "Our two brands fix exactly that: Kitchen Guard (fire-code exhaust cleaning) and THE SEALS "
        "(refrigeration gaskets) — both essential, recurring, and mobile.",
        "A protected {{informalAddress}} territory is open. Worth a look at owning the service instead of paying for it?"]},
]

SEALS_EMAILS = [
    {"cat": "Fire & Life Safety Services", "sig": SEALS_SIG,
     "subject": "a low-cost franchise serving commercial kitchens",
     "sample": {"first_name": "John", "informalAddress": "Atlanta"},
     "body": [
        "Hi {{first_name}},",
        SEALS_INTRO + " You already run a fire protection and life safety business in {{informalAddress}}, the "
        "same kind of service operation our owners build on.",
        SEALS_VALUE,
        "A protected {{informalAddress}} territory is open. Worth a quick look at how it works?"]},
    {"cat": "Oil & Grease Services", "sig": SEALS_SIG,
     "subject": "a second route on the same kitchens",
     "sample": {"first_name": "John", "informalAddress": "Houston"},
     "body": [
        "Hi {{first_name}},",
        SEALS_INTRO + " You already run grease and oil service through commercial kitchens in {{informalAddress}}, "
        "the same kitchens THE SEALS works in.",
        "We replace the refrigeration gaskets and door seals every walk-in cooler and freezer needs — low cost "
        "to start, steady repeat work.",
        "A protected {{informalAddress}} territory is open. Worth a quick look at how it works?"]},
    {"cat": "Adjacent Service-Business Owners (restoration etc. — excludes outdoor services per Riverside)", "sig": SEALS_SIG,
     "subject": "a low-cost brand for your service crew",
     "sample": {"first_name": "John", "informalAddress": "Charlotte"},
     "body": [
        "Hi {{first_name}},",
        SEALS_INTRO + " You already run a service crew in {{informalAddress}}, and built-in crews and "
        "cross-trainable staff are exactly what make THE SEALS easy to add.",
        "It's mobile B2B kitchen maintenance — refrigeration gaskets and seals on a replacement cycle — low "
        "cost to start, as a new business or alongside what you run.",
        "A protected {{informalAddress}} territory is open. Worth a quick look at how it works?"]},
    {"cat": "Restaurant & Hospitality — incl. staff & management", "sig": SEALS_SIG,
     "subject": "the cooler-gasket problem, solved",
     "sample": {"first_name": "John", "informalIndustry": "restaurant", "informalAddress": "Nashville"},
     "body": [
        "Hi {{first_name}},",
        SEALS_INTRO + " Working in a {{informalIndustry}}, you already know what a failed cooler gasket costs "
        "— spoiled product and a health-code problem.",
        "THE SEALS owners are the ones who fix it: mobile kitchen maintenance, refrigeration gaskets and seals "
        "on a replacement cycle, low cost to start with steady repeat work.",
        "A protected {{informalAddress}} territory is open. Worth a look at running the service instead of living it?"]},
]


def fill(text, s):
    for k, v in s.items():
        text = text.replace("{{" + k + "}}", v)
    return text


def add_brand(doc, title, emails):
    h = doc.add_heading(title, level=1)
    for r in h.runs:
        r.font.color.rgb = RGBColor(0x7A, 0x12, 0x12)
    for e in emails:
        sh = doc.add_heading(e["cat"], level=2)
        for r in sh.runs:
            r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        sp = doc.add_paragraph(); sp.add_run("Subject:  ").bold = True; sp.add_run(e["subject"])
        for line in e["body"]:
            doc.add_paragraph(fill(line, e["sample"]))
        for line in e["sig"]:
            doc.add_paragraph(line)


def build():
    doc = Document()
    style = doc.styles["Normal"]; style.font.name = "Calibri"; style.font.size = Pt(11)
    doc.add_paragraph("EverSmith Brands — FranDev Outreach Copies").style = doc.styles["Title"]
    doc.add_paragraph("Kitchen Guard + THE SEALS  ·  4 categories per brand").runs[0].italic = True
    add_brand(doc, "Kitchen Guard  (sender: Chelsea Hall)", KG_EMAILS)
    add_brand(doc, "THE SEALS  (sender: Steve Griffith)", SEALS_EMAILS)
    doc.save(OUT); print("wrote", OUT)


if __name__ == "__main__":
    build()
