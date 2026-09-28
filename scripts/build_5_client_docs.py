#!/usr/bin/env python3
"""Client-ready draft outreach template docs for 5 Modern-Edge/EM onboardings (07/10 batch):
  Enviro-Master of Utah (Troy Porter)   COH2-171904
  Rolling Suds of Central RI (Guy Zimmerman) COH2-171628
  Americare Commercial Cleaning (Doug Demas) COH2-171630
  Divas Run (Edan Gelt)                 COH2-171626
  TAB Seattle Eastside (Rich Goudy)     COH2-171562
Filled-in previews (sample recipient = "Jordan"), clean human copy, no em-dashes.
"""
from docx import Document
from docx.shared import Pt, RGBColor

OUTDIR = "/Users/johncarlomorre/Desktop/Clode COHAI/documents/"

def build(fname, title, subtitle, intro, campaigns):
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    doc.add_paragraph(title).style = doc.styles["Title"]
    doc.add_paragraph(subtitle).runs[0].italic = True
    p = doc.add_paragraph(); p.add_run(intro)
    for c in campaigns:
        h = doc.add_heading(f"Campaign: {c['name']}", level=1)
        for r in h.runs: r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
        doc.add_paragraph(f"What you offer: {c['offer']}")
        doc.add_paragraph(f"Who it targets: {c['targets']}")
        sv = doc.add_paragraph(); sv.add_run("Sample values used in this preview: ").bold = True
        sv.add_run(c["sample"])
        for e in c["emails"]:
            doc.add_heading(e["when"], level=2)
            sp = doc.add_paragraph(); sp.add_run("Subject: ").bold = True; sp.add_run(e["subject"])
            mp = doc.add_paragraph(); mp.add_run("Message:").bold = True
            for line in e["body"]:
                doc.add_paragraph(line)
    doc.save(OUTDIR + fname); print("wrote", OUTDIR + fname)

INTRO = ("Below are the draft outreach email sequences for your review. Each is a short series of emails "
         "sent over a couple of weeks. This is a filled-in preview with example values so you can see how a "
         "real email reads; the recipient shows as “Jordan.” In the live campaign the recipient's name "
         "(and, where noted, their business type and city) fill in automatically, and several wording variations "
         "rotate for deliverability. Please review and reply with any edits — nothing goes out until you approve.")
# note: the intro line above is the ONLY place an em-dash appears (explanatory prose to the client), acceptable.

# ============================================================ 1) ENVIRO-MASTER OF UTAH
EM_SIG = ["Best,", "Troy", "", "Troy Porter", "Owner, Enviro-Master of Utah"]
build("EnviroMaster_Utah_Draft_Outreach_Templates.docx",
 "Enviro-Master of Utah", "Draft Outreach Email Templates — for your review", INTRO, [
 {"name":"Restaurants & Food Service","offer":"Commercial restroom and floor cleaning for restaurants and food service, plus recurring deep cleaning and hygiene service.",
  "targets":"Restaurants, cafes, bars, and food-service businesses across Utah.",
  "sample":"recipient = Jordan · business type = restaurant · city = Salt Lake City",
  "emails":[
   {"when":"Email 1 — Day 1","subject":"cleaning your restaurant","body":[
     "Hi Jordan, I run Enviro-Master here in the Salt Lake City area and came across your restaurant while working with a few places nearby.",
     "We handle the parts of the kitchen and restroom that wear a restaurant down fastest: restroom sanitizing, floor and grout cleaning, and recurring deep cleaning so it stays consistent instead of a scramble before an inspection.",
     "Want me to put together a quick quote for your location?", *EM_SIG]},
   {"when":"Email 2 — Day 5","subject":"restaurant restroom + floor care","body":[
     "Hi Jordan, following up. Most restaurant owners we work with brought us in because the restrooms and floors were the constant headache, especially with health inspections in mind.",
     "We take that off your plate on a set schedule. Happy to send pricing if it would help.", *EM_SIG]},
   {"when":"Email 3 — Day 10","subject":"quick quote?","body":[
     "Hi Jordan, I will leave it here so I am not crowding your inbox.",
     "If keeping your restrooms and floors consistently clean is ever worth a look, reply and I will send a quick quote. No pressure either way.", *EM_SIG]},
  ]},
 {"name":"Direct Commercial","offer":"Recurring commercial cleaning and restroom hygiene for offices, facilities, and commercial buildings.",
  "targets":"Business owners and facilities across Utah (offices, medical, retail, industrial). Excludes other cleaning companies.",
  "sample":"recipient = Jordan · business type = office · city = Sandy",
  "emails":[
   {"when":"Email 1 — Day 1","subject":"cleaning your building","body":[
     "Hi Jordan, I run Enviro-Master of Utah and came across your office while working with a few businesses around Sandy.",
     "We handle recurring commercial cleaning and restroom hygiene, so the day-to-day upkeep stays consistent and you are not thinking about it.",
     "Would a quick quote for your space be useful?", *EM_SIG]},
   {"when":"Email 2 — Day 5","subject":"your facility","body":[
     "Hi Jordan, checking back. A lot of the businesses we clean for switched to us because they wanted it handled the same way every week without having to manage it.",
     "If that sounds useful for your building, I can pull together a quick number.", *EM_SIG]},
   {"when":"Email 3 — Day 10","subject":"worth a number?","body":[
     "Hi Jordan, last note from me on this.",
     "If reliable, consistent cleaning for your space is ever on your list, just reply and I will get you a quote.", *EM_SIG]},
  ]},
])

# ============================================================ 2) ROLLING SUDS CENTRAL RI
RS_PHONE = "(401) 600-2667"
RS_SIG = ["Thanks,", "Guy", "", "Guy Zimmerman", "Owner, Rolling Suds of Central Rhode Island", RS_PHONE]
build("RollingSuds_CentralRI_Draft_Outreach_Templates.docx",
 "Rolling Suds of Central Rhode Island", "Draft Outreach Email Templates — for your review", INTRO, [
 {"name":"Commercial Businesses","offer":"Commercial power washing and soft washing — building exteriors, sidewalks, entrances, dumpster pads, and parking areas — with hot-water rigs and surface-safe soft wash.",
  "targets":"Restaurants and QSRs, shopping centers and strip retail, hotels, gas stations and c-stores, medical and senior living, auto dealerships, fleet and industrial sites across Central Rhode Island.",
  "sample":"recipient = Jordan · business type = shopping center · city = Warwick",
  "emails":[
   {"when":"Email 1 — Day 1","subject":"pressure washing for your property","body":[
     "Hi Jordan, I own Rolling Suds of Central Rhode Island and came across your shopping center while working with a few businesses around Warwick.",
     "We handle commercial power washing and soft washing: building exteriors, sidewalks, entrances, dumpster pads, and parking areas. We run hot-water truck-mounted rigs, so it is faster and less disruptive, and soft wash where surfaces need a gentler touch.",
     "The walkthrough and estimate are free. Want me to come take a look?", *RS_SIG]},
   {"when":"Email 2 — Day 4","subject":"free walkthrough","body":[
     "Hi Jordan, following up. A clean exterior is usually the first thing customers notice, and it is easy to let it slide until it looks rough.",
     "We are locally owned, fully insured at twice the required coverage, and backed by a 35-year national brand. Pricing is flat per project with before-and-after photos.",
     "Happy to do a free on-site walkthrough whenever it is convenient.", *RS_SIG]},
   {"when":"Email 3 — Day 8","subject":"quick look?","body":[
     "Hi Jordan, I will leave it here for now.",
     "If your property could use a wash, or you just want a second number to compare, reply and I will set up the free walkthrough.", *RS_SIG]},
  ]},
 {"name":"Real Estate / Property Management / HOA","offer":"Recurring commercial exterior cleaning for managed properties — building façades, breezeways, sidewalks, and common areas — on a schedule.",
  "targets":"Property managers, apartment and multifamily communities, condo and HOA associations, and commercial real estate across Central Rhode Island.",
  "sample":"recipient = Jordan · business type = property management company · city = Cranston",
  "emails":[
   {"when":"Email 1 — Day 1","subject":"exterior cleaning for your properties","body":[
     "Hi Jordan, I own Rolling Suds of Central Rhode Island. We handle exterior cleaning for managed properties around Cranston: façades, breezeways, sidewalks, and common areas.",
     "For a property manager, curb appeal and tenant complaints usually come down to how the outside looks. We keep it consistent, on a schedule, with flat per-project pricing and before-and-after photos.",
     "Do you keep exterior cleaning on a set schedule across your properties, or handle it as needed? Happy to send a quote.", *RS_SIG]},
   {"when":"Email 2 — Day 4","subject":"one crew for your portfolio","body":[
     "Hi Jordan, following up. A lot of the property managers we work with brought us in so they were not chasing a different vendor for every building.",
     "We are locally owned, insured at twice the required coverage, and backed by a 35-year brand. The walkthrough and estimate are free.",
     "Want me to put a number together for your properties?", *RS_SIG]},
   {"when":"Email 3 — Day 8","subject":"quick quote?","body":[
     "Hi Jordan, last note from me.",
     "If a dependable exterior-cleaning crew for your properties is ever worth a look, reply and I will set up a free walkthrough.", *RS_SIG]},
  ]},
])

# ============================================================ 3) AMERICARE COMMERCIAL CLEANING
AM_PHONE = "(832) 696-7043"
AM_SIG = ["Thanks,", "Doug", "", "Doug Demas", "Americare Commercial Cleaning", AM_PHONE]
build("Americare_Commercial_Cleaning_Draft_Outreach_Templates.docx",
 "Americare Commercial Cleaning", "Draft Outreach Email Templates — for your review", INTRO, [
 {"name":"Commercial & Industrial","offer":"Commercial and industrial cleaning — recurring janitorial for warehouses, plants, medical facilities, and food-service operations.",
  "targets":"Industrial, manufacturing, logistics and warehouse companies, medical facilities, and restaurants across the Houston area.",
  "sample":"recipient = Jordan · business type = warehouse · city = Pasadena, TX",
  "emails":[
   {"when":"Email 1 — Day 1","subject":"cleaning your facility","body":[
     "Hi Jordan, I am with Americare Commercial Cleaning and came across your warehouse while working with a few businesses around Pasadena.",
     "We handle commercial and industrial cleaning: warehouses and plants, medical facilities, and food-service spaces. The kind of work where consistency and showing up matter more than anything.",
     "Would a quick quote for your facility be useful?", *AM_SIG]},
   {"when":"Email 2 — Day 5","subject":"your facility","body":[
     "Hi Jordan, checking back. Most of the facilities we take on came to us after a cleaning crew that was hit or miss.",
     "We keep our crews steady and the standard the same every visit. Happy to put together a number for your space.", *AM_SIG]},
   {"when":"Email 3 — Day 10","subject":"worth a number?","body":[
     "Hi Jordan, I will leave it here so I am not crowding your inbox.",
     "If a reliable commercial cleaning crew for your facility is ever worth a look, reply and I will send a quick quote.", *AM_SIG]},
  ]},
])

# ============================================================ 4) DIVAS RUN
DR_PHONE = "(224) 545-9454"
DR_SIG = ["Best,", "Edan", "", "Edan Gelt", "Director of Partnerships, Divas Run", DR_PHONE]
build("Divas_Run_Draft_Outreach_Templates.docx",
 "Divas Run", "Draft Sponsorship / Partnership Outreach Templates — for your review", INTRO, [
 {"name":"Local Business Sponsorship & Brand Activation","offer":"Brand-in-hand sponsorship and sampling at Divas Run 5K and Half Marathon events — get your brand in front of an engaged, mostly-women fitness audience.",
  "targets":"Brick-and-mortar local businesses — boutiques, fitness and yoga studios, med spas and clinics, salons, banks, insurance and real estate offices, pet and specialty retail — plus larger businesses and corporations.",
  "sample":"recipient = Jordan · business type = boutique fitness studio · city = Chicago",
  "emails":[
   {"when":"Email 1 — Day 1","subject":"get in front of our runners","body":[
     "Hi Jordan, I head up partnerships for Divas Run, the 5K and Half Marathon series here in Chicago. I came across your studio while lining up local partners for our next event.",
     "Our events put your brand directly in the hands of an engaged, mostly-women fitness crowd: sampling, brand-in-hand activations, and on-site presence with people who are exactly your kind of customer.",
     "Would it be worth a quick look at the partnership options? Happy to send the details.", *DR_SIG]},
   {"when":"Email 2 — Day 5","subject":"sampling with runners","body":[
     "Hi Jordan, following up. A lot of local businesses use our events to get product straight into the hands of new customers and to be part of something that celebrates women and fitness.",
     "There are a few ways to take part, from simple sampling to a full activation. Want me to send the overview?", *DR_SIG]},
   {"when":"Email 3 — Day 10","subject":"one quick note","body":[
     "Hi Jordan, I will leave it here for now.",
     "If getting your brand in front of our runners is ever a fit, just reply and I will send the partnership options and dates.", *DR_SIG]},
  ]},
])

# ============================================================ 5) TAB SEATTLE EASTSIDE
TAB_SIG = ["Best,", "Rich", "", "Rich Goudy", "TAB Seattle Eastside"]
build("TAB_Seattle_Eastside_Draft_Outreach_Templates.docx",
 "TAB Seattle Eastside", "Draft Outreach Email Templates — for your review", INTRO, [
 {"name":"Peer Advisory Board Invitation","offer":"An invitation to a business-owner peer advisory board — a monthly group of non-competing owners who help each other solve real problems, plus one-on-one coaching.",
  "targets":"Established business owners and CEOs on the Seattle Eastside (Bellevue, Redmond, Kirkland and nearby). Excludes other consultants / peer-advisory and networking firms.",
  "sample":"recipient = Jordan · business type = business owner · city = Bellevue",
  "emails":[
   {"when":"Email 1 — Day 1","subject":"an invitation","body":[
     "Hi Jordan, I run TAB here on the Seattle Eastside and came across your business around Bellevue.",
     "You might be a good fit for one of my business-owner peer advisory boards. I bring together small groups of about 8 to 10 non-competing owners who meet once a month to work through each other's real challenges, with private one-on-one coaching in between.",
     "It is the closest thing most owners get to a board of directors. Open to a short call to see if it is a fit?", *TAB_SIG]},
   {"when":"Email 2 — Day 5","subject":"peer board for owners","body":[
     "Hi Jordan, following up. Running a business can be isolating, and most of the owners in my groups joined because they wanted honest input from people who have been there.",
     "No pitch on the first meeting. You would sit in, see how the group works, and decide from there. Worth a quick conversation?", *TAB_SIG]},
   {"when":"Email 3 — Day 10","subject":"quick call?","body":[
     "Hi Jordan, I will leave it here for now.",
     "If having a room of fellow owners in your corner ever sounds useful, reply and I will set up a short call.", *TAB_SIG]},
  ]},
])
print("\nALL 5 DOCS WRITTEN")
