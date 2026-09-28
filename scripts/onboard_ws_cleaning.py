#!/usr/bin/env python3
"""W&S Quality Cleaning Service (Wica Victoriana da Silva) — COH2-172821 onboarding
(Modern Edge whitelabel). Builds the commercial-cleaning campaign scaffold + a
client-facing template doc from the onboarding spec:
  sender: Wica Victoriana da Silva / WS Quality Cleaning (her name only, no rotation)
  service: recurring commercial cleaning; decision-makers (owners, office/facility/
           property managers) at offices, medical/dental, law/accounting, schools, etc.
  offer: free estimate + complimentary on-site consultation
  geo: NYC metro (Manhattan/LI/Westchester/Queens/Bronx) — scraped separately (lead-gen)
Copy is written clean/distinct up front (no dup, "Hey" not "Hello", natural P.S.) so it
already satisfies the Birmingham-fix ticket COH2-173201.

Run:  python3 onboard_ws_cleaning.py            # preview + build template doc
      python3 onboard_ws_cleaning.py --create    # also create the DRAFT campaign
"""
import sys, json, subprocess, time, re, os
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"

G='{{#if emailType \'==\' "personal"}}{Hi|Hey} {{first_name}},{{else}}{Hi|Hey} there,{{/if}}'
SIG="<div><br></div><div>{Best|Thanks|Warm regards},</div><div>Wica</div><div>WS Quality Cleaning</div>"
PS="<div><br></div><div>P.S. The estimate is free and the on-site consultation is complimentary — just {send over a day that works|let me know a day that suits you|reply with a good day}.</div>"
def D(*p): return "".join(f"<div><br></div><div>{x}</div>" for x in p)

STEPS=[
 {"d":1,"subj":"{commercial cleaning for your space|recurring cleaning, handled|a cleaner you won't have to think about}",
  "body":G+D(
    "I run WS Quality Cleaning — we handle recurring commercial cleaning for offices, medical and dental practices, law and accounting firms, and other businesses around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.",
    "Most of the businesses we work with just want the cleaning handled reliably, on a schedule, without having to follow up. Are you looking after that in-house right now, or do you have a service?")+SIG+PS},
 {"d":3,"subj":"",
  "body":"<div>Hey {{first_name}}, following up on my note.</div>"+D(
    "The thing that usually makes the difference is consistency — the same crew to the same standard, so your space always looks right for clients and staff. We build the schedule around your hours so it's never disruptive.",
    "Want me to put together a quick quote for your space?")+SIG},
 {"d":4,"subj":"",
  "body":"<div>Hey {{first_name}}, one thing office and facility managers tell us they like — one point of contact and a checklist we actually stick to, so nothing gets missed and you're not chasing anyone.</div>"+D(
    "Happy to walk your space and show you exactly what we'd cover. Worth a quick look?")+SIG},
 {"d":4,"subj":"",
  "body":"<div>Hey {{first_name}}, like I mentioned, we're already keeping a few businesses nearby spotless.</div>"+D(
    "I can share what we do for them and what it would cost for your space — no pressure either way.",
    "Should I send over an estimate?")+SIG},
 {"d":5,"subj":"",
  "body":"<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D(
    "Whenever you want your cleaning handled reliably — nightly, weekly, or whatever fits — keep WS Quality Cleaning in mind. The estimate and walkthrough are always free.")+SIG},
]

def nested(x):
    depth=0;i=0
    while i<len(x):
        if x[i:i+2]=="{{":
            k=x.find("}}",i);i=(k+2) if k!=-1 else len(x);continue
        if x[i]=="{":
            depth+=1
            if depth>1:return True
        elif x[i]=="}":depth=max(0,depth-1)
        i+=1
    return False
def curl(method,path,payload=None,tries=8):
    args=["curl","-s","--max-time","45","-X",method,f"{BASE}{path}?api_key={KEY}","-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    d=5
    for _ in range(tries):
        out=subprocess.run(args,capture_output=True,text=True,timeout=55).stdout
        b,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b.lower(): time.sleep(d);d=min(d*2,45);continue
        try: return c,json.loads(b)
        except: return c,b
    return "429",None
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}.*?\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Jordan").replace("{{informalAddress}}","Midtown")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

def build_doc():
    from docx import Document
    from docx.shared import Pt, RGBColor
    doc=Document(); base=doc.styles["Normal"]; base.font.name="Calibri"; base.font.size=Pt(11)
    BLUE=RGBColor(0x1F,0x49,0x7D)
    h=doc.add_paragraph(); r=h.add_run("WS Quality Cleaning"); r.bold=True; r.font.size=Pt(20); r.font.color.rgb=BLUE
    s=doc.add_paragraph(); r=s.add_run("Commercial Cleaning — Draft Outreach Sequence"); r.font.size=Pt(13); r.font.color.rgb=RGBColor(0x60,0x60,0x60)
    doc.add_paragraph("Sample shown for one recipient. Name, business, and area personalize per lead; wording lightly varies across sends to protect deliverability. Free estimate + complimentary on-site consultation offer is built in.").runs[0].font.size=Pt(10)
    days=[1,4,8,12,17]
    for i,st in enumerate(STEPS):
        doc.add_paragraph()
        lbl=doc.add_paragraph(); r=lbl.add_run(f"Email {i+1}  ·  Day {days[i]}"); r.bold=True; r.font.size=Pt(12); r.font.color.rgb=BLUE
        subj=render(st["subj"])
        ps=doc.add_paragraph(); r=ps.add_run("Subject: "); r.bold=True; ps.add_run(subj if subj else "(reply on the same thread — no subject)")
        for para in render(st["body"]).split("\n\n"):
            if para.strip(): doc.add_paragraph(para.strip())
    os.makedirs("documents",exist_ok=True)
    out="documents/WS_Quality_Cleaning_Draft_Sequence.docx"
    doc.save(out); return out

if __name__=="__main__":
    probs=[f"S{i+1}" for i,s in enumerate(STEPS) if nested(s["body"]) or nested(s["subj"]) or "}}}" in s["body"]
           or any(b in s["body"].lower() for b in ("hello","walk-through","swing by"," biz "))]
    print("validation:", "PASS" if not probs else probs)
    for i,st in enumerate(STEPS):
        print("="*58,f"\nEMAIL {i+1}  subj={render(st['subj']) or '(reply)'}")
        print(render(st["body"]))
    doc=build_doc(); print("\ntemplate doc:",doc)
    if "--create" in sys.argv and not probs:
        c,r=curl("POST","/campaigns/create",{"name":"W&S Quality Cleaning Service (Wica) - Commercial Businesses","client_id":None})
        cid=(r or {}).get("id") if isinstance(r,dict) else None
        print("create:",c,"id=",cid)
        if cid:
            seqp=[{"seq_number":i+1,"seq_delay_details":{"delay_in_days":st["d"]},
                   "seq_variants":[{"variant_label":"A","subject":st["subj"],"email_body":st["body"]}]} for i,st in enumerate(STEPS)]
            c2,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":seqp}); print("sequences:",c2)
            sch={"timezone":"America/New_York","days_of_the_week":[1,2,3,4,5],"start_hour":"09:00","end_hour":"17:00","min_time_btw_emails":15,"max_new_leads_per_day":100}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print("schedule:",c3)
