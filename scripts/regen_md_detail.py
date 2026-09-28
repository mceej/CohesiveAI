#!/usr/bin/env python3
"""Deepen MD Detail Cleaning (Dena Maynard, COH2-173912) — 2 campaigns — to 8 steps + ~34
spintax-rich variants (intro/check-in families + breakup + final), modeled on our top
commercial-cleaning performer Here's Your Shine - Commercial (7.2% reply, 1.76% bounce).
  3785707  Direct Commercial   -> commercial janitorial / office / floor care
  3785708  PM/RE               -> property managers + real estate offices (janitorial + make-readies)
Branding: MD Detail Cleaning, Dena Maynard signature, Olympia WA geo, free-quote CTA.
Flat spintax; merge tags in spintax OK; no {{#if}} conditionals inside spintax groups.
Run: python3 regen_md_detail.py [--deploy]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
CO="MD Detail Cleaning"
GREET='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},|Hello {{first_name}},|{{first_name}},}{{else}}{Hi there,|Hey there,|Hello,}{{/if}}'
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the Olympia area{{/if}}'
NEAR='{{#if informalAddress}}around {{informalAddress}}{{else}}in the area{{/if}}'
IND='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your building{{/if}}'
PROP='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your properties{{/if}}'
SIG=(BR+D("{Best,|Thanks,|Talk soon,|Appreciate it,}")+D("Dena Maynard")+D(CO))
def body(*paras):
    return "".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG

# ============ Direct Commercial (janitorial) ============
DC_INTRO=[
 ("{commercial cleaning|your cleaning service|keeping your space clean}", body(GREET,
   "who takes care of the commercial cleaning for "+IND+" right now - in-house, or an outside company?",
   "We're "+CO+" - a local crew handling janitorial, office, and floor care for businesses "+NEAR+".",
   "{If you're open to it, I'd be glad to put together a free quote.|Happy to put a free quote together if you'd like.} What's a good day to take a quick look?")),
 ("{{#if informalIndustry}}Cleaning your {{informalIndustry}}{{else}}Your space{{/if}}", body(GREET,
   "I run a local commercial cleaning company and wanted to reach out - we clean for a few businesses "+NEAR+".",
   "Nightly and weekly janitorial: restrooms, entrances, floors, and common areas, on a schedule that fits your team.",
   "{Can I put together a free quote?|Mind if I send over a quick quote?}")),
 ("{a cleaner space|janitorial that shows|keeping it sharp}", body(GREET,
   "the details are what people notice - restrooms, entrances, and floors - and they're the first to slip with the wrong cleaner.",
   "We're "+CO+" - janitorial and floor care for businesses "+NEAR+".",
   "{Happy to walk the space and put a free quote together.|I'd be glad to swing by for a free quote.} What day works?")),
 ("{office cleaning|nightly janitorial|commercial cleaning}", body(GREET,
   "quick note from "+CO+" - we keep offices, clinics, and retail spaces clean and presentable "+NEAR+".",
   "Same crew every visit, a clear scope, and someone who actually answers the phone.",
   "{Want a free quote?|Can I put a number together for your space?}")),
 ("{{#if informalAddress}}Cleaning in {{informalAddress}}{{else}}Commercial cleaning{{/if}}", body(GREET,
   "reaching out from "+CO+" - janitorial, office cleaning, and floor care "+NEAR+".",
   "Most businesses we take on had a cleaner slowly slip - missed nights, rotating crews. We keep it consistent.",
   "{Could I put together a free quote?|Happy to send a free quote - what day's good?}")),
 ("{your janitorial|your cleaning|keeping your building clean}", body(GREET,
   "wanted to introduce ourselves - we're a local commercial cleaning company working "+NEAR+".",
   "Janitorial, day porter, restrooms, floors, and common areas, nightly or weekly.",
   "{The quote's free - what day works to take a look?|Happy to send a free quote - just let me know a good day.}")),
]
DC_CHECK=[
 ("", body(GREET,
   "following up on my note. Whether you've got a cleaner now or handle it in-house, it's worth a quick comparison - especially on the details that get missed, like restrooms, entrances, and floors.",
   "We build the plan around your schedule, so it's no disruption to your team.",
   "{Want me to put together a quote?|Should I send a quick number?}")),
 ("", body(GREET,
   "circling back - most owners are surprised how much sharper a space looks once the details are handled consistently.",
   "I'd be glad to walk "+IND+" and put a free quote together.",
   "{Does this week or next work better?|What day's good for a quick look?}")),
 ("", body(GREET,
   "no rush - just checking whether commercial cleaning is on your radar for "+IND+".",
   "If it's easier, I can send a ballpark based on your square footage so you have it on file.",
   "What's the best address for me to look at?")),
 ("", body(GREET,
   "wanted to follow up once more. We're already cleaning for a handful of businesses "+NEAR+", and I'd love to do the same for yours.",
   "{The quote's free|No cost for the walkthrough} - just say the word and I'll stop by.")),
]
DC_CLOSE=[
 ("", body(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever the cleaning could use a fresh set of eyes - nightly janitorial, floors, or a one-time deep clean - just reply and I'll get you a free quote.")),
 ("", body(GREET,"last note from me for now.",
   "If commercial cleaning ever comes up for "+IND+", reply here and I'll take care of it - no pressure either way.")),
]
DC_FINAL=[
 ("", body(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+CO+" in mind whenever the cleaning needs handling. Local, reliable, and quick to get back to you.")),
 ("", body(GREET,"closing the loop for now.",
   "Anytime your space could use more reliable cleaning, we're a quick reply away - free quote, no pressure.")),
]

# ============ PM/RE (property managers + real estate offices) ============
PM_INTRO=[
 ("{cleaning your properties|janitorial for your buildings|keeping your properties sharp}", body(GREET,
   "who's handling the cleaning across "+PROP+" right now - your own team, or an outside crew?",
   "I run "+CO+" - we handle janitorial and make-ready cleaning for property managers and real estate offices "+NEAR+": common areas, units between tenants, and offices.",
   "{Can I put together a quote?|Happy to send pricing if you'd like.}")),
 ("{unit turnovers|make-readies|rent-ready cleaning}", body(GREET,
   "make-readies are where we save managers the most headache - a unit cleaned and photo-ready the same week it's vacated, so vacancies don't sit.",
   "We're "+CO+", working with property teams "+NEAR+".",
   "{Worth a quick quote for your turns?|Happy to send a make-ready price list.}")),
 ("{your office & common areas|keeping tenants happy|clean common areas}", body(GREET,
   "for property managers, the common areas are what tenants notice - entries, hallways, and restrooms - and they slip fast without a crew on them.",
   "We keep them handled on a set schedule, plus unit turnovers when you need them.",
   "{Want me to put together a quote?|Mind if I send pricing?}")),
 ("{{#if informalIndustry}}Cleaning for {{informalIndustry}}{{else}}Your office{{/if}}", body(GREET,
   "quick note from "+CO+" - we keep real estate and brokerage offices "+NEAR+" clean and presentable for clients and staff.",
   "Nightly or weekly janitorial: restrooms, floors, and common areas.",
   "{Want a quote for your office?|Can I put a number together?}")),
 ("{{#if informalAddress}}Property cleaning in {{informalAddress}}{{else}}Property cleaning{{/if}}", body(GREET,
   "reaching out from "+CO+" - janitorial, common-area cleaning, and unit make-readies for property managers "+NEAR+".",
   "Same crew, clear scope, and quick to respond when something comes up.",
   "{Could I put together a quote?|Happy to send pricing - what day's good?}")),
 ("{your turnovers|between-tenant cleans|make-readies handled}", body(GREET,
   "wanted to introduce ourselves - we handle cleaning for property teams and real estate offices "+NEAR+".",
   "Common areas, unit turnovers, and office janitorial - one crew for all of it.",
   "{The quote's free - what day works?|Happy to send pricing - just let me know.}")),
]
PM_CHECK=[
 ("", body(GREET,
   "following up - whether it's common-area cleaning, unit turnovers, or your own office, we can handle it on a schedule that fits your portfolio.",
   "{Want me to put together a quote?|Should I send pricing?}")),
 ("", body(GREET,
   "circling back - managers tell us the biggest win is speed on turnovers: a unit cleaned and ready to show the same week it's vacated.",
   "Happy to line that up across "+PROP+". {Does this week or next work?|What's a good time?}")),
 ("", body(GREET,
   "no rush - just checking whether cleaning or make-readies are on your radar for "+PROP+".",
   "If it's easier, I can send a per-unit + common-area price range so you have it on file.",
   "How many properties or turns do you run in a typical month?")),
 ("", body(GREET,
   "wanted to follow up once more. We already work with a few property teams and offices "+NEAR+", and I'd love to do the same for you.",
   "{The quote's free|No cost to talk it through} - just say the word.")),
]
PM_CLOSE=[
 ("", body(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever you've got common areas to keep up, a unit turning over, or an office to clean, just reply and I'll take care of it.")),
 ("", body(GREET,"last note from me for now.",
   "If janitorial or make-ready cleaning ever comes up for "+PROP+", reply here and I'll get you pricing - no pressure either way.")),
]
PM_FINAL=[
 ("", body(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+CO+" in mind for your properties and office. Local, reliable, and quick to respond.")),
 ("", body(GREET,"closing the loop for now.",
   "Anytime you need properties cleaned, units turned, or an office kept up, we're a quick reply away - free quote, no pressure.")),
]

CAMPAIGNS=[
 (3785707,"Direct Commercial",DC_INTRO,DC_CHECK,DC_CLOSE,DC_FINAL),
 (3785708,"PM/RE",PM_INTRO,PM_CHECK,PM_CLOSE,PM_FINAL),
]
DELAYS=[1,4,7,8,8,8,8,8]

def nested(s):
    depth=0;i=0
    while i<len(s):
        if s[i:i+2]=="{{": c=s.find("}}",i); i=(c+2) if c!=-1 else len(s); continue
        if s[i]=="{":
            depth+=1
            if depth>1: return True
        elif s[i]=="}": depth=max(0,depth-1)
        i+=1
    return False
def ififspin(s):
    i=0; depth=0
    while i<len(s):
        if s[i:i+2]=="{{":
            if depth>0 and s[i:i+5]=="{{#if": return True
            c=s.find("}}",i); i=(c+2) if c!=-1 else len(s); continue
        if s[i]=="{": depth+=1
        elif s[i]=="}": depth=max(0,depth-1)
        i+=1
    return False
def curl(method,path,payload=None):
    args=["curl","-s","--max-time","55","-X",method,f"{BASE}{path}?api_key={KEY}","-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    for _ in range(6):
        out=subprocess.run(args,capture_output=True,text=True,timeout=65).stdout
        b,_,c=out.rpartition("\n")
        if c=="429": time.sleep(5); continue
        try: return c,json.loads(b)
        except: return c,b
    return "err",None
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var in ("informalIndustry","informalAddress","first_name"):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","office").replace("{{informalAddress}}","Lacey")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()
def steps_for(intro,check,close,final):
    plan=[intro,check,intro,check,intro,check,close,final]
    return [{"seq_number":i+1,"seq_delay_details":{"delay_in_days":DELAYS[i]},
             "seq_variants":[{"variant_label":chr(65+j),"subject":s,"email_body":b} for j,(s,b) in enumerate(pool)]}
            for i,pool in enumerate(plan)]

if __name__=="__main__":
    probs=[]
    for cid,lbl,i,c,cl,f in CAMPAIGNS:
        for pool in (i,c,cl,f):
            for subj,bod in pool:
                for fld,val in (("subj",subj),("body",bod)):
                    if nested(val) or "}}}" in val or "{{{" in val or ififspin(val): probs.append(f"{lbl} {fld}: {val[:44]}")
    print("validation:", "PASS" if not probs else probs[:6])
    for cid,lbl,i,c,cl,f in CAMPAIGNS:
        s=steps_for(i,c,cl,f); print(f"  {cid} {lbl}: {len(s)} steps, {sum(len(x['seq_variants']) for x in s)} variants")
    for cid,lbl,i,c,cl,f in CAMPAIGNS:
        print("="*60,f"\n{lbl} STEP1:\n"+render(i[0][1]))
    if "--deploy" in sys.argv and not probs:
        for cid,lbl,i,c,cl,f in CAMPAIGNS:
            code,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":steps_for(i,c,cl,f)})
            time.sleep(2)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences"); seq=seq or []
            print(f"deploy {cid} {lbl}: {code} -> {len(seq)} steps, {sum(len(x.get('sequence_variants') or []) for x in seq)} variants")
            time.sleep(1)
    else: print("\n(dry run - pass --deploy)")
