#!/usr/bin/env python3
"""Onboard Desert Oasis Cleaners (COH2-173938) — Modern Edge whitelabel.
Full-service commercial janitorial / office & facility cleaning, ongoing contracts, Phoenix Metro.
Targets: office buildings, investment firms, medical/dental, manufacturing, solar/tech offices
(EXCLUDE daycares + government). Positioning: local, family-owned, highly responsive, not a faceless
franchise. Sequence on our lowest-bounce cleaning cadence (Cactus Ridge 0.69-0.85% bounce). DRAFTED.

NOTE: the intake gave NO sender name ("name to put on emails" wasn't provided), so the signature is
the company line only — add the owner's name for a stronger family-owned voice before go-live.
Built 1 Direct Commercial campaign matching the stated target audience; a PM/RE campaign can be added.

Run:  python3 create_desert_oasis.py [--create]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
CO="Desert Oasis Cleaners"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the Phoenix area{{/if}}'
IND='{{#if informalIndustry}}places like your {{informalIndustry}}{{else}}offices, medical suites, and facilities{{/if}}'
SIG=BR+D("{Best,|Thanks,|Talk soon,}")+D(CO)   # no sender name provided in intake
def body(greet,*paras):
    h=D(greet)
    for p in paras: h+=BR+D(p)
    return h+SIG

DIRECT=[
 {"d":1,"subj":"{Cleaning your offices|Commercial cleaning|Keeping your facility clean|Nightly office cleaning}",
  "body":body(G1,
    "I'm with "+CO+", a local family-owned commercial cleaning company here in "+GEO+". We handle nightly and weekly janitorial for "+IND+" - same crew every visit, customizable schedule, and someone who actually picks up the phone.",
    "Can I put together a quick quote for your space?")},
 {"d":3,"subj":"",
  "body":body(G2,
    "wanted to follow up on my note. A lot of the buildings we take over had a bigger franchise that slowly slipped - rotating crews, missed nights, nobody to call when something's off.",
    "We're family-owned, so you get the same team and a direct line. Want me to put together a walkthrough and quote?")},
 {"d":4,"subj":"{A cleaning company you can reach|Keeping your space sharp|Your facility}",
  "body":body(G2,
    "one more note - most of the offices and facilities we clean just want it handled and reliable: consistent crew, clear scope, and quick answers when something comes up. That responsiveness is the whole reason clients stay with us.",
    "Happy to walk your space and show you exactly what we'd cover. Worth a quick look?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we already keep a number of offices, medical suites, and facilities around "+GEO+" spotless on ongoing contracts.",
    "I can share what we do for them and put together pricing for your space - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever you want your cleaning handled by a local team that answers the phone - nightly, weekly, or a one-time deep clean - keep "+CO+" in mind. Reliable and quick to get back to you.")},
]
CAMPAIGNS=[("Desert Oasis Cleaners - Direct Commercial (Phoenix Metro)", DIRECT, 150)]
TZ="America/Phoenix"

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
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","office").replace("{{informalAddress}}","Scottsdale")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    SPAM=("free","guarantee","discount","save","cheap","act now","limited time","risk-free","no obligation")
    probs=[]
    for nm,steps,_ in CAMPAIGNS:
        for i,s in enumerate(steps):
            for fld in ("subj","body"):
                if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"S{i+1} {fld} nested")
            low=re.sub("<[^>]+>"," ",s["body"]).lower()
            for w in SPAM:
                if re.search(r"\b"+re.escape(w)+r"\b",low): probs.append(f"S{i+1} spam '{w}'")
    print("validation:", "PASS" if not probs else probs)
    for i,s in enumerate(DIRECT):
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
            sch={"timezone":TZ,"days_of_the_week":[1,2,3,4,5],"start_hour":"09:00","end_hour":"17:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            print(f"\n=== CREATED: {cid}  {nm}")
    else: print("\n(dry run - pass --create)")
