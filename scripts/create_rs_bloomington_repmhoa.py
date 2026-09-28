#!/usr/bin/env python3
"""Rolling Suds of Bloomington-Eden Prairie (Dan Johnsen) — COH2-173955. Add a RE/PM/HOA campaign.
Cloned from Dan's own ACTIVE Commercial campaign (3680893) voice/signature/cadence and re-angled to
property managers, HOAs, and community associations (portfolios, common areas, residents/tenants).
Same 6-step structure, same signature (%sender-firstname% / %sender-name% / Rolling Suds of
Bloomington-Eden Prairie / 952-955-4285), Twin Cities geo. Matches the sibling's "free estimate" CTA
for brand consistency. Created DRAFTED (RE/PM/HOA leads + inboxes attached separately).

Run:  python3 create_rs_bloomington_repmhoa.py [--create]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
GREET='{{#if emailType \'==\' "personal"}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the Twin Cities area{{/if}}'
PROP='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your properties{{/if}}'
SIG=(BR+D("{Best,|Thanks,|Talk soon,}")+D("%sender-firstname%")+BR
     +D("%sender-name%")+D("Rolling Suds of Bloomington-Eden Prairie")+D("952-955-4285"))
def body(*paras):
    return "".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG

STEPS=[
 {"d":1,"subj":"{power washing|exterior cleaning|your properties’ exteriors}",
  "body":body(GREET,
    "who’s handling the exterior cleaning across "+PROP+" right now - your own team, or an outside crew?",
    "We’re Rolling Suds of Bloomington-Eden Prairie - power washing, soft washing, windows, and gutters for property managers and HOA communities around "+GEO+".",
    "If any of your buildings or common areas could use a refresh, I’d be glad to put together a free estimate. What day works to swing by?",
    "the estimate’s free - Thursday 1-3 or Friday 9-11 are open if you’d like me to take a look.")},
 {"d":3,"subj":"{first impressions|curb appeal|your common areas}",
  "body":body(GREET,
    "following up on my note. Entrances, walkways, and siding are the first thing residents and tenants notice, and grime builds up there fast.",
    "We can handle a full exterior wash across your properties without getting in the way of your residents’ day.",
    "Want a quick quote? Just send me the addresses to start.")},
 {"d":4,"subj":"{a quick walkthrough|worth a look|before and after}",
  "body":body(GREET,
    "most property managers we work with are surprised how much brighter a building looks after one wash - especially entrances, breezeways, and walkways where dirt collects.",
    "I’m happy to do a free walkthrough of a property or two and point out what would make the biggest difference. Does this week or next work better?")},
 {"d":5,"subj":"{a ballpark|no obligation|a quick number}",
  "body":body(GREET,
    "I know exterior cleaning is easy to push off across a portfolio. If it’s easier, I can send over a ballpark number so you have it on file for whenever you’re ready.",
    "What’s the best property address for me to look at?")},
 {"d":6,"subj":"",
  "body":body(GREET,
    "like I mentioned last week, we’d love to help keep your properties looking sharp for residents and tenants, and the estimate is completely free.",
    "Thursday 1-3 or Friday 10-12 are open if you’d like me to come take a look.")},
 {"d":7,"subj":"",
  "body":body(GREET,
    "I’ll leave it here so I’m not crowding your inbox. If exterior cleaning ever comes up for any of your properties - buildings, common areas, walkways, or gutters - just reply and I’ll get you a free quote, no pressure either way.")},
]
CAMPAIGNS=[("Rolling Suds of Bloomington - Eden Prairie (Dan Johnsen) - RE/PM/HOA", STEPS, 100)]
TZ="America/Chicago"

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
    t=t.replace("{{first_name}}","Dana").replace("{{informalIndustry}}","communities").replace("{{informalAddress}}","Eden Prairie")
    t=t.replace("%sender-firstname%","Dan").replace("%sender-name%","Dan Johnsen")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    # match sibling voice: "free"/"no obligation" allowed (client's established CTA); still block hard spam
    SPAM=("guarantee","discount","cheap","act now","limited time","risk-free")
    probs=[]
    for i,s in enumerate(STEPS):
        for fld in ("subj","body"):
            if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"S{i+1} {fld} nested")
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
            sch={"timezone":TZ,"days_of_the_week":[1,2,3,4,5],"start_hour":"08:00","end_hour":"18:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            print(f"\n=== CREATED: {cid}  {nm}")
    else: print("\n(dry run - pass --create)")
