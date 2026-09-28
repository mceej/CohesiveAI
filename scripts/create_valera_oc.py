#!/usr/bin/env python3
"""Onboard Valera House Cleaning (COH2-173535) — create 2 campaigns for Orange County, CA.
Sequences modeled on the top-performing Cascade/Cactus Ridge cleaning template, tailored per
audience, human voice (no AI tells), spam-word clean. Signature: Caleb Huth, Owner.
Created in DRAFT (leads + inboxes provisioned separately by onboarding).

Per the onboarding spec:
  Campaign 1  Direct Commercial  -> small biz: gyms, retail, restaurants, dental/medical, small
                                    dealerships. Company shown WITHOUT "House" = "Valera Cleaning".
  Campaign 2  PM/RE Outreach     -> property managers / RE investors / HOAs / owners, 40%
                                    move-in/out angle. Company = "Valera House Cleaning".
Geo (both): OC service cities only - Anaheim, Irvine, Newport Beach, Huntington Beach, Seal
            Beach, Cypress, Fullerton, La Habra, Brea, Yorba Linda, Anaheim Hills.

Run:  python3 create_valera_oc.py            # validate + preview
      python3 create_valera_oc.py --create    # create both + print ids
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}Orange County{{/if}}'
IND='{{#if informalIndustry}}places like your {{informalIndustry}}{{else}}gyms, retail shops, restaurants, and clinics{{/if}}'

def sig(company):
    return BR+D("{Best,|Thanks,|Talk soon,}")+D("Caleb Huth")+D("Owner")+D(company)
def body(company,greet,*paras):
    h=D(greet)
    for p in paras: h+=BR+D(p)
    return h+sig(company)

# ---------------- Campaign 1: Direct Commercial ("Valera Cleaning") ----------------
C1="Valera Cleaning"
COMMERCIAL=[
 {"d":1,"subj":"{Cleaning your business|Commercial cleaning|Keeping your space clean|Your storefront}",
  "body":body(C1,G1,
    "I run "+C1+", a local, family-run commercial cleaning company here in "+GEO+". We keep "+IND+" looking sharp - floors, restrooms, entryways, and the everyday upkeep.",
    "Can I put together a quick estimate for your space?")},
 {"d":3,"subj":"",
  "body":body(C1,G2,
    "wanted to follow up on my note. A lot of the places we take on had been let go a little, and the owners didn't realize how much had built up until we got in there.",
    "We can come nightly, weekly, or monthly around "+GEO+" so it always looks right for your customers and staff.",
    "Want me to send over a quick quote?")},
 {"d":4,"subj":"{A cleaner you won't think about|Keeping your space sharp|Your business}",
  "body":body(C1,G2,
    "one more thing worth mentioning - most of the businesses we work with just want the cleaning handled on a set schedule so it's one less thing on their plate. Same crew, same standard, every visit.",
    "Happy to walk your space and show you exactly what we'd cover. Worth a quick look?")},
 {"d":4,"subj":"",
  "body":body(C1,G2,
    "like I mentioned, we're already keeping a handful of shops and clinics around "+GEO+" spotless.",
    "I can share what we do for them and put together pricing for your space - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(C1,G2,
    "I'll leave it here for now. Whenever you want your cleaning handled reliably - nightly, weekly, or a one-time deep clean - keep "+C1+" in mind. We're local and quick to get back to you.")},
]
# ---------------- Campaign 2: PM/RE Outreach ("Valera House Cleaning") ----------------
C2="Valera House Cleaning"
PMRE=[
 {"d":1,"subj":"{Turnover cleaning|Move-in / move-out cleans|Unit turnovers|Make-readies}",
  "body":body(C2,G1,
    "I run "+C2+", a local cleaning company here in "+GEO+" that handles move-in / move-out cleans for property managers and owners - make-readies between tenants so units show well and turn fast.",
    "Can I put together turnover pricing for you?")},
 {"d":3,"subj":"",
  "body":body(C2,G2,
    "following up on the turnover cleaning. We handle the full make-ready - kitchens, baths, floors, and windows - on your schedule, so there's no gap between move-out and the next showing.",
    "Want me to send a make-ready price list?")},
 {"d":4,"subj":"{Rent-ready, faster|Your make-readies|Quick turns}",
  "body":body(C2,G2,
    "one thing managers tell us they like - we're set up for quick turns, so a unit can be rent-ready the same week it's vacated. No chasing a crew last minute.",
    "Worth a quick quote for your turns?")},
 {"d":4,"subj":"",
  "body":body(C2,G2,
    "like I mentioned, we already handle turnovers and recurring cleans for a few property teams around "+GEO+".",
    "Happy to share what we do for them and what it'd look like across your units - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(C2,G2,
    "I'll leave it here for now. Whenever you've got a unit turning over and need it cleaned and ready to show, keep "+C2+" in mind. Local, reliable, and quick to respond.")},
]

CAMPAIGNS=[
 ("Valera Cleaning - Direct Commercial (Orange County)", COMMERCIAL, 60),
 ("Valera House Cleaning - PM/RE Outreach (Orange County)", PMRE, 40),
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
        b,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b.lower(): time.sleep(d);d=min(d*2,45);continue
        try: return c,json.loads(b)
        except: return c,b
    return "429",None
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var in ("informalIndustry","informalAddress"):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","gym").replace("{{informalAddress}}","Irvine")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    probs=[]
    SPAM=("free","guarantee","discount","save","cheap","act now","limited time","risk-free","no obligation")
    for nm,steps,_ in CAMPAIGNS:
        for i,s in enumerate(steps):
            for fld in ("subj","body"):
                if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"{nm} S{i+1} {fld} nested/triple")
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
            print(f"create {nm}: {c} id={cid}")
            if not cid: continue
            ids.append((nm,cid))
            seqp=[{"seq_number":i+1,"seq_delay_details":{"delay_in_days":s["d"]},
                   "seq_variants":[{"variant_label":"A","subject":s["subj"],"email_body":s["body"]}]} for i,s in enumerate(steps)]
            c2,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":seqp}); print(f"  sequences: {c2}")
            sch={"timezone":"America/Los_Angeles","days_of_the_week":[1,2,3,4,5],"start_hour":"09:00","end_hour":"17:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            time.sleep(1)
        print("\n=== CREATED CAMPAIGN IDS ===")
        for nm,cid in ids: print(f"{cid}  {nm}")
    else:
        print("\n(dry run - pass --create)")
