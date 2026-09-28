#!/usr/bin/env python3
"""Onboard The Clean Crew MN (COH2-172865) — create 3 campaigns (Minneapolis / Twin Cities,
50mi from 55404). Sequences modeled on the top-performing Cascade/Cactus Ridge cleaning
template, tailored per audience, human voice (no AI tells), spam-word clean. Muhsin Ahmed
signature. Created in DRAFT (leads + inboxes provisioned separately).

  Campaign 1  Commercial Cleaning        -> offices/business parks/schools/retail/medical
  Campaign 2  Move-In / Move-Out         -> property managers / owners / RE (turnovers)
  Campaign 3  Post-Construction Cleaning -> GCs / builders / remodelers

Run:  python3 create_clean_crew_mn.py            # validate + preview
      python3 create_clean_crew_mn.py --create    # create all 3 + print ids
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
SIG=(BR+D("{Best,|Thanks,|Talk soon,}")+D("Muhsin Ahmed")+D("Business Development Manager")
     +D("The Clean Crew MN")+D("C: 612-499-7246"))
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the Twin Cities area{{/if}}'
def body(greet,*paras):
    h=D(greet)
    for p in paras: h+=BR+D(p)
    return h+SIG

# ---------------- Campaign 1: Commercial Cleaning ----------------
COMMERCIAL=[
 {"d":1,"subj":"{Cleaning your building|Commercial cleaning|Office cleaning|Keeping your space clean}",
  "body":body(G1,
    f"I run a local, family-run commercial cleaning company here in {GEO}. We keep {{{{#if informalIndustry}}}}places like your {{{{informalIndustry}}}}{{{{else}}}}offices, clinics, schools, and retail spaces{{{{/if}}}} clean - nightly janitorial, floors, restrooms, and common areas.",
    "Can I put together a quick estimate for your space?")},
 {"d":3,"subj":"",
  "body":body(G2,
    "wanted to follow up on my note. A lot of the buildings we take on had been let go a bit, and the team didn't realize how much had built up until we got in there.",
    f"We can do it nightly, weekly, or monthly around {GEO} so it always looks sharp for staff and clients.",
    "Want me to send over a quick quote?")},
 {"d":4,"subj":"{A cleaner you won't think about|Keeping your space sharp|Your building}",
  "body":body(G2,
    "one more thing worth mentioning - most of the businesses we work with just want the cleaning handled on a set schedule so they're not thinking about it. Same crew, same standard, every visit.",
    "Happy to walk your space and show you exactly what we'd cover. Worth a quick look?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we're already keeping a handful of offices and clinics nearby spotless.",
    "I can share what we do for them and put together pricing for your space - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever you want your cleaning handled reliably - nightly, weekly, or a one-time deep clean - keep The Clean Crew in mind. We're local and quick to get back to you.")},
]
# ---------------- Campaign 2: Move-In / Move-Out ----------------
MOVEIO=[
 {"d":1,"subj":"{Turnover cleaning|Move-in / move-out cleans|Unit turnovers|Make-readies}",
  "body":body(G1,
    f"I run a local cleaning company here in {GEO} that handles move-in / move-out cleans for property managers and owners - make-readies between tenants so units show well and turn fast.",
    "Can I put together turnover pricing for you?")},
 {"d":3,"subj":"",
  "body":body(G2,
    "following up on the turnover cleaning. We handle the full make-ready - kitchens, baths, floors, and windows - on your schedule, so there's no gap between move-out and the next showing.",
    "Want me to send a make-ready price list?")},
 {"d":4,"subj":"{Rent-ready, faster|Your make-readies|Quick turns}",
  "body":body(G2,
    "one thing managers tell us they like - we're set up for quick turns, so a unit can be rent-ready the same week it's vacated. No chasing a crew last minute.",
    "Worth a quick quote for your turns?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we already handle turnovers for a few property teams nearby.",
    "Happy to share what we do for them and what it'd look like across your units - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever you've got a unit turning over and need it cleaned and ready to show, keep The Clean Crew in mind. Local, reliable, and quick to respond.")},
]
# ---------------- Campaign 3: Post-Construction ----------------
POSTCON=[
 {"d":1,"subj":"{Post-construction cleaning|Final clean?|Your job site|Cleanup crew?}",
  "body":body(G1,
    f"I run a local cleaning company here in {GEO} that handles post-construction cleans for builders and GCs - rough, final, and touch-up so the space is move-in ready for handover.",
    "Can I put together a quote for your next job?")},
 {"d":3,"subj":"",
  "body":body(G2,
    f"following up - we do the final clean on a lot of builds and remodels around {GEO}. Dust-down, windows, floors, and fixtures, handled to your timeline so it hands over clean.",
    "Want me to send pricing for final cleans?")},
 {"d":4,"subj":"{The final clean|After the build|Your next job}",
  "body":body(G2,
    "one thing GCs tell us they like - we work around your punch list, so the final clean never holds up your closeout or handover.",
    "Worth a quick quote on your next one?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we're already the final-clean crew for a few builders nearby.",
    "Happy to share what we do for them and quote your next job - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever you've got a build wrapping up and need the final clean done right and on schedule, keep The Clean Crew in mind. Quick to respond and easy to work with.")},
]

CAMPAIGNS=[
 ("The Clean Crew MN - Commercial Cleaning", COMMERCIAL, 100),
 ("The Clean Crew MN - Move-In/Move-Out Cleaning", MOVEIO, 40),
 ("The Clean Crew MN - Post-Construction Cleaning", POSTCON, 40),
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
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","office").replace("{{informalAddress}}","Minneapolis")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    probs=[]
    SPAM=("free","guarantee","discount","save","cheap","act now","limited time")
    for nm,steps,_ in CAMPAIGNS:
        for i,s in enumerate(steps):
            for fld in ("subj","body"):
                if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"{nm} S{i+1} {fld} nested/triple")
            low=re.sub("<[^>]+>"," ",s["body"]).lower()
            for w in SPAM:
                if re.search(r"\b"+re.escape(w)+r"\b",low): probs.append(f"{nm} S{i+1} spam '{w}'")
    print("validation:", "PASS" if not probs else probs)
    print("="*60,"\nPREVIEW — Commercial Cleaning")
    for i,s in enumerate(COMMERCIAL):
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
            sch={"timezone":"America/Chicago","days_of_the_week":[1,2,3,4,5],"start_hour":"09:00","end_hour":"17:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            time.sleep(1)
        print("\n=== CREATED CAMPAIGN IDS ===")
        for nm,cid in ids: print(f"{cid}  {nm}")
    else:
        print("\n(dry run — pass --create)")
