#!/usr/bin/env python3
"""Anago Miami (South Florida) & St. Louis — COH2-173075.
Creates a commercial-cleaning SUBCONTRACTING campaign for each location, modeled on
the proven Griffs subcontracting structure (3616814) but adapted to janitorial /
post-construction cleaning. Targets GCs, property/facility managers, and larger
facility-services firms that subcontract cleaning to a reliable local crew.

Campaigns are created in DRAFT (no leads, not started) — safe. Sequences + schedule
installed. Lead sourcing + inbox assignment are flagged separately before launch.

Run:  python3 anago_subcontracting.py            # preview copy only
      python3 anago_subcontracting.py --create    # create both campaigns
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"

G='{{#if emailType \'==\' "personal"}}{Hey|Hi} {{first_name}}{{else}}{Hey|Hi} there{{/if}}'
def SIG(co): return f"<div><br></div><div>{{Best|Thanks|Talk soon}},</div><div>%sender-firstname%</div><div>{co}</div>"

def steps(co, metro):
    S=lambda body: body
    return [
     {"d":1,"subj":"{cleaning sub|a reliable cleaning crew|your janitorial scope|cleaning help for your properties}",
      "body":(G+f", quick question — do you have a commercial cleaning crew you're happy with for your "
        "{properties|buildings|projects}, or is that ever a scramble to cover?"
        f"<div><br></div><div>I run {co}. We handle {{nightly janitorial and post-construction cleanups|ongoing janitorial and one-time cleans|day-to-day cleaning and post-construction work}} for "
        f"{{property managers|GCs|facility teams}} around {metro}.</div>"
        "<div><br></div><div>Happy to be your backup or your go-to whenever a cleaning scope comes up.</div>"+SIG(co))},
     {"d":3,"subj":"",
      "body":(G+", just following up."
        "<div><br></div><div>Most of the {property managers|GCs} we work with keep us on call so they're not scrambling to cover cleaning last minute. Licensed, insured, and we show up when we say we will.</div>"
        "<div><br></div><div>Want me to put together a quick quote on one of your {buildings|properties}?</div>"+SIG(co))},
     {"d":4,"subj":"",
      "body":(G+", one more from me."
        "<div><br></div><div>The thing most of our partners point to is simple — they hand off the cleaning and stop hearing about it. Whether it's nightly janitorial or a post-construction clean, we can cover it.</div>"
        "<div><br></div><div>Worth a quick call to see if we'd be a fit?</div>"+SIG(co))},
     {"d":4,"subj":"",
      "body":(G+f", like I mentioned, we're already covering a few accounts around {metro}."
        "<div><br></div><div>Happy to share what we do for them and what it would look like for your {properties|buildings} — no pressure either way.</div>"
        "<div><br></div><div>Should I send over a short overview?</div>"+SIG(co))},
     {"d":5,"subj":"",
      "body":(G+", I'll leave it here for now."
        f"<div><br></div><div>Whenever you need a cleaning crew you can count on — backup or full-time — keep {co} in mind. We're local and quick to get back to you.</div>"+SIG(co))},
    ]

LOCS=[
 {"name":"Anago of St. Louis - Subcontracting","co":"Anago of St. Louis","metro":"the St. Louis metro","tz":"America/Chicago"},
 {"name":"Anago of South Florida - Subcontracting","co":"Anago of South Florida","metro":"South Florida","tz":"America/New_York"},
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
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Mike").replace("%sender-firstname%","Sam")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    probs=[]
    for L in LOCS:
        for s in steps(L["co"],L["metro"]):
            if nested(s["subj"]) or nested(s["body"]) or "}}}" in s["body"]: probs.append(f"{L['co']} nested/triple")
    print("validation:", "PASS" if not probs else probs)
    print("="*64,"\nPREVIEW — St. Louis")
    for i,s in enumerate(steps("Anago of St. Louis","the St. Louis metro")):
        print(f"\n--- STEP {i+1} (day {s['d']}) subj: {render(s['subj']) or '(same thread)'}")
        print(render(s["body"]))
    if "--create" in sys.argv and not probs:
        for L in LOCS:
            c,r=curl("POST","/campaigns/create",{"name":L["name"],"client_id":None})
            cid=(r or {}).get("id") if isinstance(r,dict) else None
            print(f"\ncreate {L['name']}: {c} id={cid}")
            if not cid: print("  !! create failed:",str(r)[:200]); continue
            seqp=[{"seq_number":i+1,"seq_delay_details":{"delay_in_days":s["d"]},
                   "seq_variants":[{"variant_label":"A","subject":s["subj"],"email_body":s["body"]}]}
                  for i,s in enumerate(steps(L["co"],L["metro"]))]
            c2,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":seqp}); print(f"  sequences: {c2}")
            sch={"timezone":L["tz"],"days_of_the_week":[1,2,3,4,5],"start_hour":"09:00","end_hour":"17:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":100,"schedule_start_time":None}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            time.sleep(1)
    else:
        print("\n(dry run — pass --create to build)")
