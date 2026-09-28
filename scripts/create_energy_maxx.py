#!/usr/bin/env python3
"""Onboard Energy Maxx (COH2-173538) — 1 campaign, commercial natural-gas / energy-management
outreach for NE Ohio (Mahoning / Trumbull / Cuyahoga / Columbiana / Summit counties).
Sequence structure modeled on our lowest-bounce, well-performing cadence (Cactus Ridge 0.69%
bounce / Here's Your Shine 7.2% reply) — short, human, soft CTA, heavy spintax, spam-word clean —
but with energy-cost-reduction content. Signature: Chuck Schiffhauer, Sales Representative.
Created DRAFTED (leads + the 24 emsolutions.com inboxes provisioned separately).

Run:  python3 create_energy_maxx.py            # validate + preview
      python3 create_energy_maxx.py --create    # create + print id
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}Northeast Ohio{{/if}}'
IND='{{#if informalIndustry}}operations like your {{informalIndustry}}{{else}}manufacturers, warehouses, and facilities{{/if}}'
SIG=BR+D("{Best,|Thanks,|Talk soon,}")+D("Chuck Schiffhauer")+D("Sales Representative")+D("Energy Maxx")
def body(greet,*paras,ps=None):
    h=D(greet)
    for p in paras: h+=BR+D(p)
    h+=SIG
    if ps: h+=BR+D(ps)
    return h

STEPS=[
 {"d":1,"subj":"{Your energy costs|Your natural gas rate|Your utility spend|A quick look at your energy rate}",
  "body":body(G1,
    "I work with commercial businesses around "+GEO+" on their natural gas and energy costs. A lot of "+IND+" are sitting on energy contracts priced well above what's on the market right now.",
    "Can I take a quick look at your current rate and see where it lands? No cost to check.",
    ps="P.S. Even a small rate difference adds up fast at commercial volume.")},
 {"d":3,"subj":"",
  "body":body(G2,
    "wanted to follow up on my note. Most of the businesses we review are quietly overpaying on natural gas — the contract just renews at a higher rate each term and nobody catches it.",
    "Happy to run a quick comparison against your latest bill and show you the number. Want me to?")},
 {"d":4,"subj":"{How the review works|A quick look at your rate}",
  "body":body(G2,
    "one more note - the review is simple. You send over a recent energy bill, we benchmark your rate against current market pricing, and you see exactly where you'd trim. Nothing to switch just to find out.",
    "Worth a quick look at yours?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we've helped a number of facilities around "+GEO+" lock in better energy pricing before their contracts renewed.",
    "I can put the same review together for you - just need one recent bill. Want me to?")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever you want a second set of eyes on your natural gas and energy rates - no cost to see where you stand - just reply and I'll take a look.")},
]
CAMPAIGNS=[("Energy Maxx - Commercial Energy & Natural Gas Management (NE Ohio)", STEPS, 200)]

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
        b,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b.lower(): time.sleep(d);d=min(d*2,45);continue
        try: return c,json.loads(b)
        except: return c,b
    return "429",None
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var in ("informalIndustry","informalAddress","first_name"):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Dave").replace("{{informalIndustry}}","plant").replace("{{informalAddress}}","Youngstown")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    SPAM=("free","guarantee","discount","save","cheap","act now","limited time","risk-free","no obligation")
    probs=[]
    for nm,steps,_ in CAMPAIGNS:
        for i,s in enumerate(steps):
            for fld in ("subj","body"):
                if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"S{i+1} {fld} nested/triple")
            low=re.sub("<[^>]+>"," ",s["body"]).lower()
            for w in SPAM:
                if re.search(r"\b"+re.escape(w)+r"\b",low): probs.append(f"S{i+1} spam '{w}'")
    print("validation:", "PASS" if not probs else probs)
    for i,s in enumerate(STEPS):
        print("="*60,f"\nSTEP {i+1} (day {s['d']}) subj: {render(s['subj']) or '(reply)'}")
        print(render(s["body"]))
    if "--create" in sys.argv and not probs:
        for nm,steps,cap in CAMPAIGNS:
            c,r=curl("POST","/campaigns/create",{"name":nm,"client_id":None})
            cid=(r or {}).get("id") if isinstance(r,dict) else None
            print(f"\ncreate {nm}: {c} id={cid}")
            if not cid: continue
            seqp=[{"seq_number":i+1,"seq_delay_details":{"delay_in_days":s["d"]},
                   "seq_variants":[{"variant_label":"A","subject":s["subj"],"email_body":s["body"]}]} for i,s in enumerate(steps)]
            c2,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":seqp}); print(f"  sequences: {c2}")
            sch={"timezone":"America/New_York","days_of_the_week":[1,2,3,4,5],"start_hour":"08:00","end_hour":"17:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            print(f"\n=== CREATED: {cid}  {nm}")
    else: print("\n(dry run - pass --create)")
