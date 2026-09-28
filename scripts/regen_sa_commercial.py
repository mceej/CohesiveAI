#!/usr/bin/env python3
"""Regenerate Rolling Suds of San Antonio (Justin Tindall) - Commercial (3748464) with many more
sequences + variations. Modeled on our top-performing Rolling Suds commercial campaigns
(Chattanooga 17.3% reply / Westchester-Stamford 2.26% bounce, 12 variants/step) — 8 steps, a deep
pool of spintax-rich A/B variants per step, alternating "noticed your property" intros with
"in the area again" check-ins, then a breakup + final. Keeps the campaign's existing branding:
Rolling Suds of San Antonio, %sender-firstname%/%sender-name% signature, phone spintax, free-estimate
CTA (the Rolling Suds standard). Flat spintax only (no nested single-brace -> no literal-brace leaks).

Run:  python3 regen_sa_commercial.py            # validate + preview
      python3 regen_sa_commercial.py --deploy     # replace sequences on 3748464
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
CID=3748464
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
CO="Rolling Suds of San Antonio"
GREET='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},|Hello {{first_name}},|{{first_name}},}{{else}}{Hi there,|Hey there,|Hello,}{{/if}}'
AREA='{{#if informalAddress}}{{informalAddress}}{{else}}the San Antonio area{{/if}}'
NEAR='{{#if informalAddress}}near your place in {{informalAddress}}{{else}}in your area{{/if}}'
IND='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your building{{/if}}'
SIG=(BR+D("{Best,|Thanks,|Talk soon,|Appreciate it,}")+D("%sender-firstname%")+BR
     +D("%sender-name%")+D(CO)+D("{(830) 268-3784|830-268-3784|830.268.3784|830 268 3784}"))
def body(*paras):
    return "".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG

# ---------- INTRO pool (first-touch "noticed your property") ----------
INTRO=[
 ("{pressure washing|power washing}", body(GREET,
   "I was "+NEAR+" the other day and noticed "+IND+" could use a wash out front.",
   "We're "+CO+" - a local crew doing power washing, soft washing, windows, and gutters for commercial properties around "+AREA+".",
   "{If it could use a refresh, I'd be glad to put together a free estimate.|Happy to put a free estimate together if you'd like.} What day works to swing by?")),
 ("{{#if informalIndustry}}{{informalIndustry}} washing?{{else}}Your building's exterior{{/if}}", body(GREET,
   "quick question - who's handling the exterior cleaning for "+IND+" right now, your own team or an outside crew?",
   "We're "+CO+" - we keep commercial properties around "+AREA+" looking sharp: building washing, sidewalks, storefronts, and concrete.",
   "{Want me to put together a free estimate?|Mind if I send over a free quote?}")),
 ("{exterior cleaning|building washing}", body(GREET,
   "the front of a building says a lot before anyone walks in, and grime on the siding, walkways, and entry builds up faster than most people notice.",
   "We're "+CO+" - power washing and soft washing for businesses around "+AREA+".",
   "{Happy to take a look and put together a free estimate.|I'd be glad to swing by for a free estimate.} What day's good?")),
 ("{a cleaner exterior|curb appeal}", body(GREET,
   "I'll keep this short - we're a local power washing crew and I noticed "+IND+" while working "+NEAR+".",
   "We handle the whole exterior in one visit: building, walkways, entryways, dumpster pads, and gutters.",
   "{Want a free estimate?|Can I put a quick number together for you?} Just send the address to start.")),
 ("{{#if informalAddress}}Pressure washing in {{informalAddress}}{{else}}Commercial pressure washing{{/if}}", body(GREET,
   "reaching out from "+CO+" - we do commercial power washing and soft washing around "+AREA+".",
   "A single wash makes a bigger difference than most owners expect, especially on entries, sidewalks, and siding.",
   "{Could I put together a free estimate for "+IND+"?|Mind if I swing by and send a free quote?}")),
 ("{your storefront|your property's exterior}", body(GREET,
   "noticed "+IND+" could use some attention out front and wanted to reach out.",
   "We're "+CO+" - building washing, storefronts, sidewalks, concrete, and gutters for businesses around "+AREA+".",
   "{The estimate's free - what day works to take a look?|Happy to send a free quote - just let me know a good day.}")),
]
# ---------- CHECK-IN pool (follow-ups, reply on thread) ----------
CHECKIN=[
 ("", body(GREET,
   "following up on my note - I'm back around "+AREA+" this week and figured I'd check in.",
   "We knock out the full exterior in one trip - building, walkways, entry, and gutters - so it's one less thing to juggle.",
   "{Want a quick quote?|Worth a free estimate?} Just send the address to start.")),
 ("", body(GREET,
   "circling back - most owners are surprised how much brighter the place looks after one wash, especially the entry and walkways where dirt collects.",
   "I'd be glad to do a free walkthrough of "+IND+" and point out what'd make the biggest difference.",
   "{Does this week or next work better?|What day works for a quick look?}")),
 ("", body(GREET,
   "no rush on this - just checking whether exterior cleaning is on your radar for "+IND+".",
   "If it's easier, I can send a ballpark number so you have it on file for whenever you're ready.",
   "What's the best address for me to look at?")),
 ("", body(GREET,
   "wanted to follow up once more. We're already keeping a handful of properties around "+AREA+" looking sharp, and I'd love to do the same for yours.",
   "{The estimate's free|No cost for the quote} - just say the word and I'll swing by.")),
 ("", body(GREET,
   "checking back in - if the timing's better down the road, I'm happy to line up a wash before your busy season.",
   "{Want me to put a quick number together?|Should I send over a free estimate?}")),
]
# ---------- CLOSE (step 7) ----------
CLOSE=[
 ("", body(GREET,
   "I'll leave it here so I'm not crowding your inbox.",
   "Whenever the exterior needs a refresh - power washing, soft washing, windows, or gutters - just reply and I'll get you a free quote.")),
 ("", body(GREET,
   "last note from me for now.",
   "If exterior cleaning ever comes up for "+IND+", reply here and I'll take care of it - no pressure either way.")),
 ("", body(GREET,
   "I'll step back for now so I'm not filling your inbox.",
   "The door's open whenever you want a free estimate on the building, walkways, or lot.")),
]
# ---------- FINAL (step 8) ----------
FINAL=[
 ("", body(GREET,
   "one last note - if now's not the time, no worries at all.",
   "Keep "+CO+" in mind whenever the exterior needs attention. We're local and quick to get back to you.")),
 ("", body(GREET,
   "wrapping up here. Whenever you're ready for a wash - or just want a number on file - reply and I'll help.")),
 ("", body(GREET,
   "closing the loop for now. Anytime the property could use a refresh, we're a quick reply away - free estimate, no pressure.")),
]

# steps: (delay, pool)
PLAN=[(1,INTRO),(8,CHECKIN),(8,INTRO),(8,CHECKIN),(8,INTRO),(8,CHECKIN),(8,CLOSE),(8,FINAL)]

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
    args=["curl","-s","--max-time","55","-X",method,f"{BASE}{path}?api_key={KEY}","-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    d=5
    for _ in range(tries):
        out=subprocess.run(args,capture_output=True,text=True,timeout=65).stdout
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
    t=t.replace("{{first_name}}","Mark").replace("{{informalIndustry}}","dealership").replace("{{informalAddress}}","Boerne")
    t=t.replace("%sender-firstname%","Justin").replace("%sender-name%","Justin Tindall")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

def build():
    seqs=[]
    for i,(delay,pool) in enumerate(PLAN):
        vars=[]
        for j,(subj,bod) in enumerate(pool):
            vars.append({"variant_label":chr(65+j),"subject":subj,"email_body":bod})
        seqs.append({"seq_number":i+1,"seq_delay_details":{"delay_in_days":delay},"seq_variants":vars})
    return seqs

if __name__=="__main__":
    probs=[]; tot=0
    for i,(delay,pool) in enumerate(PLAN):
        for j,(subj,bod) in enumerate(pool):
            tot+=1
            for fld,val in (("subj",subj),("body",bod)):
                if nested(val) or "}}}" in val or "{{{" in val: probs.append(f"S{i+1}{chr(65+j)} {fld} nested/triple")
    print(f"steps: {len(PLAN)} | total variants: {tot}")
    print("validation:", "PASS" if not probs else probs)
    # preview first variant of each step
    for i,(delay,pool) in enumerate(PLAN):
        subj,bod=pool[0]
        print("="*60,f"\nSTEP {i+1} (day {delay}) [{len(pool)} variants] subj: {render(subj) or '(reply)'}")
        print(render(bod))
    if "--deploy" in sys.argv and not probs:
        c,r=curl("POST",f"/campaigns/{CID}/sequences",{"sequences":build()})
        time.sleep(2)
        _,seq=curl("GET",f"/campaigns/{CID}/sequences"); seq=seq or []
        nv=sum(len(s.get('sequence_variants') or []) for s in seq)
        print(f"\ndeploy {CID}: {c} -> now {len(seq)} steps, {nv} variants")
    else: print("\n(dry run - pass --deploy)")
