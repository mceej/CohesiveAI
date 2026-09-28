#!/usr/bin/env python3
"""Client-facing Revised Outreach Templates .docx for Stratus Clean (Steve Turner),
whitelabel partner Modern Edge (kevin@modernedge.io, iluma@modernedge.io).

Built per COH2-171584 — Steve's feedback: "These look fine for option A. As you go
down the options, it gets more AI Bot... pls keep it / make it appear more
human/professional." Day-1 Version A is kept exactly as approved; every other email
was rewritten to match its human, plain, professional voice.

Renders straight from the LIVE revised Smartlead sequences (campaign 3552206) so the
preview matches exactly what's deployed.
"""
import json, re, html
from docx import Document
from docx.shared import Pt, RGBColor

DOCS = "/Users/johncarlomorre/Desktop/Clode COHAI/documents"
LIVE = "/private/tmp/claude-501/-Users-johncarlomorre/4fc89356-ea18-4bbb-9ca1-4807b3140783/scratchpad/stratus_verify.json"
OUT = f"{DOCS}/Stratus_Clean_Revised_Outreach_Templates.docx"

EX = {"first_name": "John", "informalAddress": "Frederick", "informalIndustry": "clinic"}

def render(s):
    out = s
    out = re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",
                 lambda m: m.group(1), out)
    out = re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",
                 lambda m: m.group(1), out)
    for k, v in EX.items():
        out = out.replace("{{%s}}" % k, v)
    out = re.sub(r'\{([^{}]*)\}', lambda m: m.group(1).split('|')[0], out)
    out = out.replace('</div><div>', '\n').replace('<div>', '').replace('</div>', '')
    out = out.replace('<br>', '')
    out = re.sub(r'<[^>]+>', '', out)
    return [ln for ln in html.unescape(out).split('\n')]

LIVE_SEQ = json.load(open(LIVE))
DELAY = {1: "Day 1", 2: "Day 3", 3: "Day 4", 4: "Day 5"}

def variant_subject(seqnum, label, raw):
    if raw:
        return render(raw)[0]
    return "(no subject — sends as a reply on the same thread)"

doc = Document()
style = doc.styles["Normal"]; style.font.name = "Calibri"; style.font.size = Pt(11)

doc.add_paragraph("Stratus Clean").style = doc.styles["Title"]
doc.add_paragraph("Revised Outreach Email Templates — for your review").runs[0].italic = True

intro = doc.add_paragraph()
intro.add_run("Thanks for the note. We kept ")
intro.add_run("Day 1, Version A").bold = True
intro.add_run(" exactly as you approved it, and reworked every other email so it reads the "
              "same way — plain, human, and professional, with the AI-sounding phrasing taken out. ")
intro.add_run("Below is a filled-in preview with example values so you can see how a real email "
              "reads; the recipient is shown as ")
intro.add_run("“John”").bold = True
intro.add_run(". In the live campaign the recipient's name, business type, and area fill in "
              "automatically, and a couple of wording variations rotate for deliverability. "
              "Nothing goes out until you approve.")

sn = doc.add_paragraph(); sn.add_run("Sender: ").bold = True
sn.add_run("Sends under your inboxes as Steve Turner. Replies and notifications route to "
           "sturner@stratusclean.com / (301) 615-0202.")

meta = doc.add_paragraph(); meta.add_run("Sample values used in this preview: ").bold = True
meta.add_run("recipient = John · business type = clinic · area = Frederick")

cad = doc.add_paragraph(); cad.add_run("How it runs: ").bold = True
cad.add_run("Four emails over about two weeks — Day 1, then check-ins on Day 3, Day 4, and "
            "Day 5. Each step has two versions (A and B) that rotate for deliverability.")

LABEL_NOTE = {
    (1, "A"): "  — approved, unchanged",
    (1, "B"): "  — revised",
}

for s in LIVE_SEQ:
    n = s["seq_number"]
    h = doc.add_heading(f"Email {n} — {DELAY[n]}", level=1)
    for r in h.runs:
        r.font.color.rgb = RGBColor(0x1F, 0x38, 0x64)
    for v in s["sequence_variants"]:
        label = v["variant_label"]
        note = LABEL_NOTE.get((n, label), "  — revised" if not (n == 1 and label == "A") else "")
        doc.add_heading(f"Version {label}{note}", level=2)
        sp = doc.add_paragraph(); sp.add_run("Subject: ").bold = True
        sp.add_run(variant_subject(n, label, v["subject"]))
        mp = doc.add_paragraph(); mp.add_run("Message:").bold = True
        for line in render(v["email_body"]):
            doc.add_paragraph(line)

doc.save(OUT)
print("wrote", OUT)
