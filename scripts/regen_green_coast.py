#!/usr/bin/env python3
"""Regenerate Green Coast Building Services (Leonel Garcia, COH2-173944) — 3 commercial-janitorial
campaigns — with many more sequences + variations. Modeled on our top commercial-cleaning performer
Here's Your Shine - Commercial (7.2% reply, 1.76% bounce, 80 variants): deep pool of spintax-rich A/B
variants per step, alternating intro/check-in families + breakup + final, 8 steps. Each campaign's
copy is tailored to its service line. Branding kept: Green Coast Building Services, Leonel Garcia /
President (hardcoded - client said "only Leonel," no rotation), San Diego County geo, free-quote CTA.
Flat spintax only; no {{#if}} inside spintax groups.

  3773524  Janitorial / Commercial
  3773525  Retail / HOA
  3773526  Floor / Carpet Care

Run:  python3 regen_green_coast.py [--deploy]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
CO="Green Coast Building Services"
GREET='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},|Hello {{first_name}},|{{first_name}},}{{else}}{Hi there,|Hey there,|Hello,}{{/if}}'
AREA='{{#if informalAddress}}{{informalAddress}}{{else}}San Diego County{{/if}}'
NEAR='{{#if informalAddress}}around {{informalAddress}}{{else}}in the area{{/if}}'
IND='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your building{{/if}}'
PROP='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your property{{/if}}'
SIG=(BR+D("{Best,|Thanks,|Talk soon,|Appreciate it,}")+D("Leonel Garcia")+D("President")+D(CO))
def body(*paras):
    return "".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG

# ============ 1) JANITORIAL / COMMERCIAL ============
J_INTRO=[
 ("{commercial janitorial|your building's cleaning|nightly janitorial}", body(GREET,
   "who's handling the janitorial for "+IND+" right now - your own team, or an outside crew?",
   "We're "+CO+" - nightly janitorial, day porter, restrooms, and common areas for commercial properties around "+AREA+".",
   "{Can I put together a free quote?|Happy to send a free quote if you'd like.} What day works to swing by?")),
 ("{{#if informalIndustry}}Cleaning your {{informalIndustry}}{{else}}Your facility{{/if}}", body(GREET,
   "I run a local commercial janitorial company here in "+AREA+" and wanted to reach out - we clean for a few properties "+NEAR+".",
   "Offices, medical buildings, retail spaces - same crew every visit, clear scope, someone who answers the phone.",
   "{Mind if I put together a free quote?|Can I send over a quick quote?}")),
 ("{reliable janitorial|a crew you won't think about|keeping it consistent}", body(GREET,
   "most buildings we take over had a cleaner slowly slip - missed nights, rotating crews, details left undone.",
   "We keep the same crew on your property so the standard holds, visit after visit.",
   "{Happy to walk the building and put a free quote together.|I'd be glad to swing by for a free quote.} Worth a quick look?")),
 ("{office & medical cleaning|janitorial for your building|keeping your space sharp}", body(GREET,
   "quick note from "+CO+" - we handle nightly and weekly janitorial for offices, clinics, and retail around "+AREA+".",
   "Restrooms, floors, entryways, and common areas, on a schedule that fits your building.",
   "{Want a free quote?|Can I put a number together for your property?}")),
 ("{{#if informalAddress}}Janitorial in {{informalAddress}}{{else}}Commercial janitorial{{/if}}", body(GREET,
   "reaching out from "+CO+" - commercial janitorial and day porter around "+AREA+".",
   "Most property managers we work with just want the cleaning handled and off their plate. That's what we do.",
   "{Could I put together a free quote?|Happy to send a free quote - what day's good?}")),
 ("{your janitorial|keeping your building clean|day porter & janitorial}", body(GREET,
   "wanted to introduce ourselves - we're a local commercial janitorial company working "+NEAR+".",
   "Nightly janitorial, day porter, restrooms, floors, and common areas.",
   "{The quote's free - what day works to take a look?|Happy to send a free quote - just let me know a good day.}")),
]
J_CHECK=[
 ("", body(GREET,
   "following up on my note. Whether you've got a cleaner now or handle it in-house, it's worth a quick comparison - especially on the details that slip, like restrooms, entrances, and floors.",
   "We build the plan around your building's schedule, so it's no disruption to your team.",
   "{Want me to put together a quote?|Should I send a quick number?}")),
 ("", body(GREET,
   "circling back - most managers are surprised how much sharper a building looks once the details are handled consistently.",
   "I'd be glad to walk "+IND+" and put a free quote together.",
   "{Does this week or next work better?|What day's good for a quick look?}")),
 ("", body(GREET,
   "no rush - just checking whether janitorial is on your radar for "+IND+".",
   "If it's easier, I can send a ballpark based on your square footage so you have it on file.",
   "What's the best address for me to look at?")),
 ("", body(GREET,
   "wanted to follow up once more. We're already keeping a handful of offices and clinics around "+AREA+" spotless, and I'd love to do the same for yours.",
   "{The quote's free|No cost for the walkthrough} - just say the word and I'll stop by.")),
]
J_CLOSE=[
 ("", body(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever your janitorial could use a fresh set of eyes - nightly, day porter, or a one-time deep clean - just reply and I'll get you a free quote.")),
 ("", body(GREET,"last note from me for now.",
   "If commercial janitorial ever comes up for "+IND+", reply here and I'll take care of it - no pressure either way.")),
]
J_FINAL=[
 ("", body(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+CO+" in mind whenever the cleaning needs handling. Local, reliable, and quick to get back to you.")),
 ("", body(GREET,"closing the loop for now.",
   "Anytime your building could use more reliable janitorial, we're a quick reply away - free quote, no pressure.")),
]

# ============ 2) RETAIL / HOA ============
R_INTRO=[
 ("{keeping your center clean|retail & HOA upkeep|common-area cleaning}", body(GREET,
   "who's keeping the common areas clean for "+PROP+" right now - your own team, or an outside crew?",
   "We're "+CO+" - day porter, common-area cleaning, lot sweeping, pressure washing, and graffiti removal for retail centers and HOA communities around "+AREA+".",
   "{Can I put together a free quote?|Happy to send a free quote if you'd like.}")),
 ("{curb appeal|first impressions|your common areas}", body(GREET,
   "for retail centers and HOAs, the little things drive complaints - trash by the entries, dirty walkways, tagged walls - and they pile up fast without a porter on it.",
   "We keep it handled on a set schedule so tenants and residents never notice the buildup.",
   "{Want me to send a quick quote?|Mind if I put a free quote together?}")),
 ("{one vendor for the exterior|keeping your property sharp|your center's upkeep}", body(GREET,
   "one thing managers like - one vendor for the whole exterior: porter, sweeping, pressure washing, and graffiti, so you're not juggling three crews.",
   "We're "+CO+", serving retail centers and HOA communities around "+AREA+".",
   "{Worth a quick walkthrough and free quote?|Happy to swing by for a free quote - what day works?}")),
 ("{{#if informalAddress}}Property upkeep in {{informalAddress}}{{else}}Retail & HOA cleaning{{/if}}", body(GREET,
   "reaching out from "+CO+" - we keep retail centers and HOA communities clean and presentable around "+AREA+".",
   "Common areas, walkways, lots, and graffiti - handled on a schedule.",
   "{Could I put together a free quote?|Happy to send a free quote - what's a good day?}")),
 ("{keeping tenants happy|your walkways & lot|day porter for your center}", body(GREET,
   "wanted to introduce ourselves - we handle exterior and common-area cleaning for properties "+NEAR+".",
   "Day porter, lot sweeping, pressure washing, and graffiti removal, so your center always looks right.",
   "{The quote's free - what day works to take a look?|Happy to send a free quote - just let me know a good day.}")),
 ("{{#if informalIndustry}}Upkeep for {{informalIndustry}}{{else}}Your property{{/if}}", body(GREET,
   "quick note from "+CO+" - common-area cleaning and exterior upkeep for retail centers and HOAs around "+AREA+".",
   "Same crew, clear scope, and quick to respond when something comes up.",
   "{Want a free quote?|Can I put a number together for your property?}")),
]
R_CHECK=[
 ("", body(GREET,
   "following up on the property upkeep. Entrances, walkways, and common areas are the first thing tenants and residents notice, and grime builds up there fast.",
   "We can keep it handled without getting in the way of your day.",
   "{Want a quick quote?|Should I send a free estimate?}")),
 ("", body(GREET,
   "circling back - for centers and communities, curb appeal is what keeps tenants and residents happy and complaints down.",
   "I'd be glad to walk "+PROP+" and point out what'd make the biggest difference.",
   "{Does this week or next work better?|What day's good for a quick look?}")),
 ("", body(GREET,
   "no rush - just checking whether common-area cleaning is on your radar for "+PROP+".",
   "If it's easier, I can send a ballpark so you have it on file for whenever you're ready.",
   "What's the best property address for me to look at?")),
 ("", body(GREET,
   "wanted to follow up once more. We already keep a few centers and communities around "+AREA+" looking sharp, and I'd love to do the same for yours.",
   "{The quote's free|No cost for the walkthrough} - just say the word.")),
]
R_CLOSE=[
 ("", body(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever your center or community needs the exterior and common areas kept up - porter, sweeping, pressure washing, or graffiti - just reply and I'll get you a free quote.")),
 ("", body(GREET,"last note from me for now.",
   "If property upkeep ever comes up for "+PROP+", reply here and I'll take care of it - no pressure either way.")),
]
R_FINAL=[
 ("", body(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+CO+" in mind whenever the property needs upkeep. Local, reliable, and quick to respond.")),
 ("", body(GREET,"closing the loop for now.",
   "Anytime your center or community could use more reliable upkeep, we're a quick reply away - free quote, no pressure.")),
]

# ============ 3) FLOOR / CARPET CARE ============
F_INTRO=[
 ("{floor & carpet care|keeping your floors sharp|carpet cleaning}", body(GREET,
   "how are the floors and carpet holding up in "+IND+" - handled in-house, or with an outside crew?",
   "We're "+CO+" - strip and wax, buffing, tile and grout, and deep carpet extraction for businesses around "+AREA+".",
   "{Want a free quote for your space?|Happy to put a free quote together if you'd like.}")),
 ("{first impression|your floors & carpet|keeping it looking new}", body(GREET,
   "floors and carpet are the first thing people notice walking in - scuffed VCT or matted carpet makes even a clean building look tired.",
   "We can get them back to sharp and keep them there, on a schedule that works around your hours.",
   "{Want me to put together a free quote?|Mind if I take a look and send a number?}")),
 ("{strip & wax|tile & grout|carpet extraction}", body(GREET,
   "quick note from "+CO+" - we handle floor and carpet care for offices and facilities around "+AREA+".",
   "Strip and wax, buffing, tile and grout, and hot-water carpet extraction - after hours, so your space is ready before your team walks in.",
   "{Worth a quick look at your floors?|Happy to swing by for a free quote - what day works?}")),
 ("{{#if informalAddress}}Floor care in {{informalAddress}}{{else}}Floor & carpet care{{/if}}", body(GREET,
   "reaching out from "+CO+" - floor and carpet care around "+AREA+".",
   "Whether it's a one-time reset or a regular care schedule, we keep floors and carpet looking new.",
   "{Could I put together a free quote?|Happy to send a free quote - what's a good day?}")),
 ("{your floors|keeping floors sharp|floor care for your building}", body(GREET,
   "wanted to introduce ourselves - we do floor and carpet care for businesses "+NEAR+".",
   "Strip and wax, buffing, tile and grout, and deep carpet extraction.",
   "{The quote's free - what day works to take a look?|Happy to send a free quote - just let me know a good day.}")),
 ("{{#if informalIndustry}}Floor care for {{informalIndustry}}{{else}}Your floors{{/if}}", body(GREET,
   "how often do the floors and carpet in "+IND+" get a deep clean? For most buildings it's overdue by the time anyone notices.",
   "We're "+CO+" - floor and carpet specialists around "+AREA+".",
   "{Want a free quote?|Can I put a number together for your space?}")),
]
F_CHECK=[
 ("", body(GREET,
   "following up - most owners are surprised how much brighter a space looks after one floor and carpet service, especially entries and high-traffic lanes.",
   "We work around your hours, so there's no disruption to your team.",
   "{Want a quick quote?|Should I send a free estimate?}")),
 ("", body(GREET,
   "circling back - if the floors or carpet are looking tired, a single reset makes a big difference, and a light schedule keeps them there.",
   "I'd be glad to take a look at "+IND+" and put a free quote together.",
   "{Does this week or next work better?|What day's good?}")),
 ("", body(GREET,
   "no rush - just checking whether floor or carpet care is on your radar for "+IND+".",
   "If it's easier, I can send a ballpark based on your square footage so you have it on file.",
   "What's the best address for me to look at?")),
 ("", body(GREET,
   "wanted to follow up once more. We already keep the floors and carpet sharp for a few offices and facilities around "+AREA+", and I'd love to do the same for yours.",
   "{The quote's free|No cost for the walkthrough} - just say the word.")),
]
F_CLOSE=[
 ("", body(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever your floors or carpet need a reset - or a regular care schedule - just reply and I'll get you a free quote.")),
 ("", body(GREET,"last note from me for now.",
   "If floor or carpet care ever comes up for "+IND+", reply here and I'll take care of it - no pressure either way.")),
]
F_FINAL=[
 ("", body(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+CO+" in mind whenever the floors or carpet need attention. Local and quick to get back to you.")),
 ("", body(GREET,"closing the loop for now.",
   "Anytime your space could use sharper floors or carpet, we're a quick reply away - free quote, no pressure.")),
]

CAMPAIGNS=[
 (3773524,"Janitorial / Commercial",J_INTRO,J_CHECK,J_CLOSE,J_FINAL),
 (3773525,"Retail / HOA",R_INTRO,R_CHECK,R_CLOSE,R_FINAL),
 (3773526,"Floor / Carpet Care",F_INTRO,F_CHECK,F_CLOSE,F_FINAL),
]
DELAYS=[1,4,7,8,8,8,8,8]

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
def ififspin(s):
    # detect a {{#if}} CONDITIONAL placed INSIDE a single-brace spintax group (risky).
    # merge tags like {{first_name}} inside spintax are fine, so only flag {{#if.
    i=0; depth=0
    while i<len(s):
        if s[i:i+2]=="{{":
            if depth>0 and s[i:i+5]=="{{#if": return True
            c=s.find("}}",i); i=(c+2) if c!=-1 else len(s); continue
        if s[i]=="{": depth+=1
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
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","office").replace("{{informalAddress}}","San Diego")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

def steps_for(intro,check,close,final):
    plan=[intro,check,intro,check,intro,check,close,final]
    seqs=[]
    for i,pool in enumerate(plan):
        vs=[{"variant_label":chr(65+j),"subject":subj,"email_body":bod} for j,(subj,bod) in enumerate(pool)]
        seqs.append({"seq_number":i+1,"seq_delay_details":{"delay_in_days":DELAYS[i]},"seq_variants":vs})
    return seqs

if __name__=="__main__":
    probs=[]
    for cid,lbl,intro,check,close,final in CAMPAIGNS:
        for pool in (intro,check,close,final):
            for subj,bod in pool:
                for fld,val in (("subj",subj),("body",bod)):
                    if nested(val) or "}}}" in val or "{{{" in val or ififspin(val):
                        probs.append(f"{lbl} {fld}: {val[:40]}")
    print("validation:", "PASS" if not probs else probs[:8])
    for cid,lbl,intro,check,close,final in CAMPAIGNS:
        s=steps_for(intro,check,close,final)
        nv=sum(len(x['seq_variants']) for x in s)
        print(f"  {cid} {lbl}: {len(s)} steps, {nv} variants")
    # preview one intro from each campaign
    for cid,lbl,intro,check,close,final in CAMPAIGNS:
        print("="*60,f"\n{lbl} — STEP 1 sample:\n"+render(intro[0][1]))
    if "--deploy" in sys.argv and not probs:
        for cid,lbl,intro,check,close,final in CAMPAIGNS:
            c,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":steps_for(intro,check,close,final)})
            time.sleep(2)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences"); seq=seq or []
            nv=sum(len(x.get('sequence_variants') or []) for x in seq)
            print(f"deploy {cid} {lbl}: {c} -> {len(seq)} steps, {nv} variants")
            time.sleep(1)
    else: print("\n(dry run - pass --deploy)")
