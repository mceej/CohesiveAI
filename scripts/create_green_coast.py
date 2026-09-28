#!/usr/bin/env python3
"""Onboard Green Coast Building Services (Leonel Garcia, COH2-173944) — Modern Edge whitelabel.
3 campaigns, commercial janitorial for San Diego County, targeting property managers / decision
makers (exclude residential). Sequences on our lowest-bounce cleaning cadence (Cactus Ridge
0.69-0.85% bounce / Here's Your Shine 7.2% reply): short, human, soft CTA, spintax, spam-clean.
Signature: Leonel Garcia, President (only his name - no rotation per the spec). Free quotes offer.
Created DRAFTED.

  1  Janitorial / Commercial   -> nightly janitorial / day porter for offices, medical, retail
  2  Retail / HOA              -> retail centers + HOA common areas (porter, sweeping, pressure wash)
  3  Floor / Carpet Care       -> strip & wax, buffing, tile & grout, carpet extraction

Run:  python3 create_green_coast.py [--create]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
CO="Green Coast Building Services"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}San Diego County{{/if}}'
IND='{{#if informalIndustry}}properties like your {{informalIndustry}}{{else}}offices, medical buildings, and retail centers{{/if}}'
SIG=BR+D("{Best,|Thanks,|Talk soon,}")+D("Leonel Garcia")+D("President")+D(CO)
def body(greet,*paras):
    h=D(greet)
    for p in paras: h+=BR+D(p)
    return h+SIG

JANITORIAL=[
 {"d":1,"subj":"{Janitorial for your building|Commercial cleaning|Keeping your property clean|Nightly janitorial}",
  "body":body(G1,
    "I run "+CO+", a commercial janitorial company here in "+GEO+". We handle nightly janitorial, day porter, restrooms, and common areas for "+IND+" - reliable crews and a consistent standard every visit.",
    "Can I put together a quick quote for your property? Quotes are on us.")},
 {"d":3,"subj":"",
  "body":body(G2,
    "wanted to follow up on my note. A lot of the buildings we take over had a cleaning company that slowly slipped - missed nights, rotating crews, details left undone.",
    "We keep the same crew on your property so the standard holds. Want me to put together a walkthrough and quote?")},
 {"d":4,"subj":"{A janitorial team you won't think about|Keeping your building sharp|Your property}",
  "body":body(G2,
    "one more note - most property managers we work with just want the cleaning handled and off their plate: same crew, clear scope, someone who answers the phone.",
    "Happy to walk the building and show you exactly what we'd cover. Worth a quick look?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we're already keeping a number of offices and medical buildings around "+GEO+" spotless.",
    "I can share what we do for them and put together pricing for your property - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever you want your janitorial handled reliably - nightly, day porter, or a one-time deep clean - keep "+CO+" in mind. Local, responsive, and quick to get back to you.")},
]
RETAIL_HOA=[
 {"d":1,"subj":"{Keeping your center clean|Retail & HOA upkeep|Common-area cleaning|Your property's curb appeal}",
  "body":body(G1,
    "I run "+CO+" - we keep retail centers and HOA communities around "+GEO+" clean and presentable: day porter, common-area cleaning, lot sweeping, pressure washing, and graffiti removal.",
    "Can I put together a quick quote for your property? No charge to take a look.")},
 {"d":3,"subj":"",
  "body":body(G2,
    "following up on the property upkeep. For retail centers and HOAs, the little things drive complaints - trash by the entries, dirty walkways, tagged walls - and they pile up fast without a porter on it.",
    "We can keep it handled on a set schedule. Want me to send a quick quote?")},
 {"d":4,"subj":"{Curb appeal, handled|Your common areas|Keeping tenants happy}",
  "body":body(G2,
    "one thing managers tell us they like - one vendor for the whole exterior: porter, sweeping, pressure washing, and graffiti, so they're not juggling three crews.",
    "Worth a quick walkthrough and quote for your property?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we already keep a few centers and HOA communities around "+GEO+" looking sharp.",
    "Happy to share what we do for them and quote your property - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever your center or community needs the exterior and common areas kept up, keep "+CO+" in mind. Local, reliable, and quick to respond.")},
]
FLOOR_CARPET=[
 {"d":1,"subj":"{Floor & carpet care|Keeping your floors sharp|Floor care for your building|Carpet cleaning}",
  "body":body(G1,
    "I run "+CO+" - we handle floor and carpet care for "+IND+" around "+GEO+": strip and wax, buffing, tile and grout, and deep carpet extraction, on a schedule that keeps everything looking new.",
    "Want a quick quote for your space? Quotes are on us.")},
 {"d":3,"subj":"",
  "body":body(G2,
    "wanted to follow up. Floors and carpet are the first thing people notice walking in - scuffed VCT or matted carpet makes even a clean building look tired.",
    "We can get them back to sharp and keep them there. Want me to put together pricing?")},
 {"d":4,"subj":"{First impression, handled|Your floors & carpet|Keeping it looking new}",
  "body":body(G2,
    "one more note - we work around your hours, so strip-and-wax or extraction happens after close and the space is ready before your team walks in.",
    "Worth a quick look at your floors?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we already keep the floors and carpet sharp for a few offices and facilities around "+GEO+".",
    "Happy to share what we do for them and quote your space - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever your floors or carpet need a reset - or a regular care schedule - keep "+CO+" in mind. Local and quick to get back to you.")},
]
CAMPAIGNS=[
 ("Green Coast Building Services (Leonel Garcia) - Janitorial / Commercial", JANITORIAL, 120),
 ("Green Coast Building Services (Leonel Garcia) - Retail / HOA", RETAIL_HOA, 100),
 ("Green Coast Building Services (Leonel Garcia) - Floor / Carpet Care", FLOOR_CARPET, 80),
]
TZ="America/Los_Angeles"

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
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","office building").replace("{{informalAddress}}","San Diego")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    SPAM=("free","guarantee","discount","save","cheap","act now","limited time","risk-free","no obligation")
    probs=[]
    for nm,steps,_ in CAMPAIGNS:
        for i,s in enumerate(steps):
            for fld in ("subj","body"):
                if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"{nm} S{i+1} {fld} nested")
            low=re.sub("<[^>]+>"," ",s["body"]).lower()
            for w in SPAM:
                if re.search(r"\b"+re.escape(w)+r"\b",low): probs.append(f"{nm} S{i+1} spam '{w}'")
    print("validation:", "PASS" if not probs else probs)
    for nm,steps,_ in CAMPAIGNS:
        print("="*64,f"\nPREVIEW - {nm}")
        for i,s in enumerate(steps):
            print(f"\n--- STEP {i+1} (day {s['d']}) subj: {render(s['subj']) or '(reply)'}")
            print(render(s["body"]))
    if "--create" in sys.argv and not probs:
        ids=[]
        for nm,steps,cap in CAMPAIGNS:
            c,r=curl("POST","/campaigns/create",{"name":nm,"client_id":None})
            cid=(r or {}).get("id") if isinstance(r,dict) else None
            print(f"\ncreate {nm}: {c} id={cid}")
            if not cid: continue
            ids.append((nm,cid))
            seqp=[{"seq_number":i+1,"seq_delay_details":{"delay_in_days":s["d"]},
                   "seq_variants":[{"variant_label":"A","subject":s["subj"],"email_body":s["body"]}]} for i,s in enumerate(steps)]
            c2,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":seqp}); print(f"  sequences: {c2}")
            sch={"timezone":TZ,"days_of_the_week":[1,2,3,4,5],"start_hour":"09:00","end_hour":"17:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            time.sleep(1)
        print("\n=== CREATED CAMPAIGN IDS ===")
        for nm,cid in ids: print(f"{cid}  {nm}")
    else: print("\n(dry run - pass --create)")
