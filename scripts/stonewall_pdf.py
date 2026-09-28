#!/usr/bin/env python3
"""Stonewall (Jeff DeMarey) — deploy the client-approved PDF templates
(Stonewall_Outreach_Templates.pdf, "Clean version - salutations revised") across all 3
campaigns. Copy transcribed verbatim from the PDF; greeting = prospect name only ("John,");
signature = "Best, / Jeff DeMarey / Stonewall Insurance Group Inc." Only light spintax on
the sign-off and the recurring closing CTA (the light variation we told Jeff we apply).

Structure per PDF: Email 1 (Variants A-D) + Follow-up 1 + Follow-up 2 = 3 steps.

Run:  python3 stonewall_pdf.py            # validate + preview
      python3 stonewall_pdf.py --deploy    # apply per-campaign in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
G='{{#if first_name}}{{first_name}},{{else}}Hi there,{{/if}}'
CLOSE='{Best,|Best regards,}'
SIGLINE='<div>Jeff DeMarey</div><div>Stonewall Insurance Group Inc.</div>'
def B(*paras):
    h=f"<div>{G}</div>"
    for p in paras: h+=f"<div><br></div><div>{p}</div>"
    return h+f"<div><br></div><div>{CLOSE}</div>{SIGLINE}"
# light-spintax closing CTAs (sentence-initial)
QL ="{I'd be happy to|Happy to} take a quick look at what you have now and identify any gaps or weak spots."
QLR="{I'd be happy to|Happy to} review what you have now and identify any gaps or weak spots."
QLL="{I'd be happy to|Happy to} review your current limits and identify any gaps or weak spots."

C1={"E1":[
 ("collector car shop coverage", B(
   "When was the last time your shop's coverage was reviewed by someone who understands collector vehicles?",
   "We work with collector car businesses, including museums, restoration shops, dealers, storage facilities, and specialty shops. A standard business policy may look fine on paper, but customer-owned vehicles, garagekeepers, test drives, parts, tools, and vehicles in your care need to be handled correctly.",
   QL)),
 ("the collector car side", B(
   "We insure collector car businesses, and one of the biggest issues we see is garagekeepers coverage - protecting customers' collector vehicles while they are in your care, custody, or control.",
   "This is an area where a standard policy can leave a shop exposed if it is not set up correctly.",
   "If your renewal is coming up, I'd be happy to take a quick look at what you have now and identify any gaps or weak spots.")),
 ("your restoration shop", B(
   "If your renewal is coming up, or you just want a second set of eyes on your coverage, we can help.",
   "Stonewall works with collector car businesses, including restoration shops, museums, dealers, and specialty garages. We understand the difference between insuring a regular repair shop and a business handling customer-owned collector vehicles.",
   QLR)),
 ("specialty coverage for collector car shops", B(
   "Is your collector car business covered on a true specialty garage policy, or are you relying on a standard business policy?",
   "There is a big difference when you are working on customer-owned collector vehicles.",
   "We help collector car businesses make sure garagekeepers, liability, and related exposures are handled correctly.",
   QL))],
 "FU1":("", B(
   "Still worth having us take a quick look at your shop coverage?",
   "Even if everything is fine, you'll at least know the garagekeepers and customer-vehicle exposure are set up correctly.")),
 "FU2":("", B(
   "The coverage gap many collector car shops find out about too late is garagekeepers - customers' vehicles while they are in your care.",
   QLL))}

C2={"E1":[
 ("your repair shop coverage", B(
   "When was the last time your shop insurance was reviewed against how your business actually operates?",
   "We work with auto repair and body shops, and the two areas that need to be right are garage liability and garagekeepers. Customer vehicles, test drives, employees moving vehicles, tools, lifts, parts, and shop operations all need to be looked at properly.",
   QL)),
 ("auto shop insurance", B(
   "We handle insurance for auto repair and body shops, and one of the most common issues we see is garagekeepers coverage - customers' vehicles while they are in your care.",
   "A policy can look fine at renewal, but still miss important exposures around customer vehicles and daily shop operations.",
   "If your renewal is coming up, I'd be happy to review what you have now and identify any gaps or weak spots.")),
 ("your repair shop", B(
   "If your shop is coming up on renewal, or you just want to know how your current coverage compares, we can help.",
   "Stonewall works with auto repair and body shops and understands garage liability, garagekeepers, customer vehicles, test drives, and shop operations.",
   QL)),
 ("garagekeepers coverage", B(
   "Is your shop properly covered for customers' vehicles, or are you mainly relying on general liability?",
   "That difference matters.",
   "We help auto repair and body shops make sure garage liability and garagekeepers are set up correctly.",
   QL))],
 "FU1":("", B(
   "Still worth a quick look at your shop coverage?",
   "I can review the basics and help identify any gaps or weak spots in your garage liability and garagekeepers coverage.")),
 "FU2":("", B(
   "One of the most common gaps we see with repair shops is garagekeepers - customers' vehicles while they are in your care.",
   QLL))}

C3={"E1":[
 ("your detail shop coverage", B(
   "When was the last time your detail shop coverage was reviewed?",
   "Detail shops often have more customer-vehicle exposure than they realize. General liability alone may not properly address customers' vehicles while they are in your care, on your lot, or being moved by your staff.",
   QL)),
 ("detailing shop insurance", B(
   "We handle insurance for auto detailing shops, and the area we see missed most often is garagekeepers - customers' vehicles while they are on your lot or in your care.",
   "That matters because a customer's car can be damaged even when the work itself was done correctly.",
   "If your renewal is coming up, I'd be happy to review what you have now and identify any gaps or weak spots.")),
 ("your detail shop", B(
   "If your detail shop is coming up on renewal, or you just want a second opinion on your current coverage, we can help.",
   "We work with auto-related businesses and understand the customer-vehicle exposure that comes with detailing.",
   QL)),
 ("customer vehicles in your care", B(
   "Is your detail shop properly covered for customers' vehicles, or just general liability?",
   "That is an important difference.",
   "We help detail shops make sure customer vehicles, garagekeepers, and liability exposures are handled correctly.",
   QL))],
 "FU1":("", B(
   "Still worth a quick look at your detail shop coverage?",
   "I can review whether the policy properly addresses customers' vehicles while they are in your care and identify any gaps or weak spots.")),
 "FU2":("", B(
   "The issue many detail shops find out about too late is garagekeepers - customers' vehicles while they are on your lot or in your care.",
   QLL))}

CAMPAIGNS={3541152:C1, 3541153:C2, 3541154:C3}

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
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","John"); t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()
def build(cid):
    cfg=CAMPAIGNS[cid]
    _,cur=curl("GET",f"/campaigns/{cid}/sequences"); cur=cur or []
    payload=[]
    s1=cur[0] if cur else {}; vars1=s1.get("sequence_variants") or []
    v1=[]
    for j,(subj,body) in enumerate(cfg["E1"]):
        vv={"variant_label":chr(65+j),"subject":subj,"email_body":body}
        if j<len(vars1) and vars1[j].get("id"): vv["id"]=vars1[j]["id"]
        v1.append(vv)
    st1={"seq_number":1,"seq_delay_details":{"delay_in_days":(s1.get("seq_delay_details") or {}).get("delayInDays",1)},"seq_variants":v1}
    if s1.get("id"): st1["id"]=s1["id"]
    payload.append(st1)
    for idx,key in enumerate(["FU1","FU2"],start=1):
        subj,body=cfg[key]
        st=cur[idx] if idx<len(cur) else None
        v0=(st.get("sequence_variants") or [{}])[0] if st else {}
        vv={"variant_label":"A","subject":subj,"email_body":body}
        if v0.get("id"): vv["id"]=v0["id"]
        step={"seq_number":idx+1,"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",5) if st else 5},"seq_variants":[vv]}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload

if __name__=="__main__":
    probs=[]
    for cid,cfg in CAMPAIGNS.items():
        for subj,body in cfg["E1"]+[cfg["FU1"],cfg["FU2"]]:
            if nested(body) or "}}}" in body: probs.append(f"{cid} nested/triple")
            for bad in ("David","classic car","motorcycle"," thin ","generic"):
                if bad in body: probs.append(f"{cid} '{bad}'")
    print("validation:", "PASS" if not probs else probs)
    cfg=CAMPAIGNS[3541152]
    print("="*58,"\nPREVIEW Campaign 1")
    for j,(subj,body) in enumerate(cfg["E1"]):
        print(f"\n-- E1{chr(65+j)} subj: {render(subj)}"); print(render(body))
    for k in ["FU1","FU2"]:
        print(f"\n-- {k}:"); print(render(cfg[k][1]))
    if "--deploy" in sys.argv and not probs:
        for cid in CAMPAIGNS:
            c,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid)})
            time.sleep(1.5)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences"); seq=seq or []
            print(f"deploy {cid}: {c} -> {len(seq)} steps {[len(s.get('sequence_variants') or []) for s in seq]}")
            time.sleep(0.6)
    else: print("\n(dry run)")
