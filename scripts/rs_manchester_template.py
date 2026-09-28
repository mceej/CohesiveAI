#!/usr/bin/env python3
"""Rolling Suds of Manchester (COH2-173461) — implement En's proposed pressure-washing
template. Step 1 = En's exact template; steps 2-6 = distinct follow-ups in the same voice.
Applied to both campaigns (3601257 Commercial, 3601260 RE/PM/HOA). Signature uses
%sender-firstname% so it matches each sending inbox (the campaign rotates unbranded
fake-name inboxes) — flagged separately if Tim wants his name hardcoded instead.

Run:  python3 rs_manchester_template.py            # validate + preview
      python3 rs_manchester_template.py --deploy    # apply to both in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
CIDS=[3601257,3601260]
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
G1='{{#if emailType \'==\' "personal"}}{Hey|Hi} {{first_name}}{{else}}{Hey|Hi} there{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
CO='{{#if informalIndustry}}{{informalIndustry}}{{else}}building{{/if}}'
CITY='{{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}'
CITYAREA='{{#if informalAddress}}the {{informalAddress}} area{{else}}the area{{/if}}'
SIG=BR+D("{Best|Thanks},")+D("%sender-firstname%")+D("Rolling Suds of Manchester")
PS=BR+D("P.S. The estimate is free — just send over a day that works.")
def body(*paras,ps=False):
    h="".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG
    return h+PS if ps else h

STEPS=[
 # Step 1 — En's exact template
 {"subj":"{Your exterior|Exterior cleaning|A quick question about your building}",
  "body":body(
    G1+" — I was heading back from {a job|an estimate} and I noticed your building's exterior could use some attention.",
    "We're a commercial pressure washing company serving "+CITYAREA+" — pressure washing, soft washing, and window washing.",
    "Would it help if I stopped by for a quick walkthrough and estimate?", ps=True)},
 # Step 2
 {"subj":"",
  "body":body(
    G2+" just following up on my note.",
    "The exterior stuff — building washing, sidewalks, entryways — builds up slowly, so it's easy to miss until it's obvious to everyone walking in.",
    "Happy to take a quick look and get you a number. What day works?")},
 # Step 3
 {"subj":"",
  "body":body(
    G2+" one more from me.",
    "We knock out the whole exterior in a single visit — pressure washing, soft washing, and windows — so you're not juggling different crews.",
    "Want me to stop by and put together that estimate?")},
 # Step 4
 {"subj":"{Keeping your exterior sharp|What we've done nearby}",
  "body":body(
    G2+" like I mentioned, we're already keeping a few places around "+CITY+" looking sharp.",
    "Happy to do the same for yours — the walkthrough and estimate are on me. What day's good?")},
 # Step 5
 {"subj":"",
  "body":body(
    G2+" no rush on this.",
    "If now's not the right time, just let me know if it's worth circling back before the busy season. The estimate's free whenever you want it.")},
 # Step 6
 {"subj":"",
  "body":body(
    G2+" I'll leave it here so I'm not filling your inbox.",
    "Whenever the exterior needs a refresh — pressure washing, soft washing, or windows — just reply and I'll stop by.")},
]

def nested(s):
    depth=0;i=0
    while i<len(s):
        if s[i:i+2]=="{{":
            c=s.find("}}",i); i=(c+2) if c!=-1 else len(s); continue
        if s[i]=="{":
            depth+=1
            if depth>1: return True
        elif s[i]=="}": depth=max(0,depth-1)
        i+=1
    return False
def curl(method,path,payload=None,tries=8):
    args=["curl","-s","--max-time","45","-X",method,f"{BASE}{path}?api_key={KEY}","-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    d=5
    for _ in range(tries):
        out=subprocess.run(args,capture_output=True,text=True,timeout=55).stdout
        b_,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b_.lower(): time.sleep(d);d=min(d*2,45);continue
        try: return c,json.loads(b_)
        except: return c,b_
    return "429",None
def build(cid):
    _,cur=curl("GET",f"/campaigns/{cid}/sequences"); cur=cur or []
    payload=[]
    for i,s in enumerate(STEPS):
        st=cur[i] if i<len(cur) else None
        v0=(st.get("sequence_variants") or [{}])[0] if st else {}
        var={"variant_label":"A","subject":s["subj"],"email_body":s["body"]}
        if v0.get("id"): var["id"]=v0["id"]
        step={"seq_number":i+1,"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",[1,4,4,4,5,5][i]) if st else [1,4,4,4,5,5][i]},"seq_variants":[var]}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var in ("informalIndustry","informalAddress","first_name"):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Mike").replace("{{informalIndustry}}","storefront").replace("{{informalAddress}}","Manchester")
    t=t.replace("%sender-firstname%","Grace")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    probs=[f"S{i+1}" for i,s in enumerate(STEPS) if nested(s['body']) or nested(s['subj']) or "}}}" in s['body']]
    print("validation:", "PASS" if not probs else probs)
    for i,s in enumerate(STEPS):
        print("="*54,f"\nSTEP {i+1} subj: {render(s['subj']) or '(reply)'}")
        print(render(s["body"]))
    if "--deploy" in sys.argv and not probs:
        for cid in CIDS:
            c,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid)})
            time.sleep(1.5)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences"); seq=seq or []
            print(f"deploy {cid}: {c} -> {len(seq)} steps")
            time.sleep(0.6)
    else: print("\n(dry run)")
