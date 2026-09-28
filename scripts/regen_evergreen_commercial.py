#!/usr/bin/env python3
"""Regenerate Evergreen Cleaning Group (Joel Klopstein) - Commercial (3747412) with many more
sequences + variations. Modeled on our top commercial-CLEANING performer Here's Your Shine -
Commercial (3620801: 7.2% reply, 1.76% bounce, 80 variants) — deep pool of spintax-rich A/B variants
per step, alternating "who handles your cleaning / noticed your space" intros with check-ins, then a
breakup + final. Keeps the campaign's existing branding: Evergreen Cleaning Group,
%sender-firstname%/%sender-name% signature, "the Chicago area" geo, free-quote CTA. Cleaning content
(janitorial / office / floor care), flat spintax only (no nested single-brace -> no literal-{ leaks).

Run:  python3 regen_evergreen_commercial.py [--deploy]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
CID=3747412
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
CO="Evergreen Cleaning Group"
GREET='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},|Hello {{first_name}},|{{first_name}},}{{else}}{Hi there,|Hey there,|Hello,}{{/if}}'
AREA='{{#if informalAddress}}{{informalAddress}}{{else}}the Chicago area{{/if}}'
NEAR='{{#if informalAddress}}around {{informalAddress}}{{else}}in the area{{/if}}'
IND='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your space{{/if}}'
SIG=(BR+D("{Best,|Thanks,|Talk soon,|Appreciate it,}")+D("%sender-firstname%")+BR
     +D("%sender-name%")+D(CO))
def body(*paras):
    return "".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG

INTRO=[
 ("{commercial cleaning|your cleaning service|keeping your space clean}", body(GREET,
   "who takes care of the commercial cleaning for "+IND+" right now - in-house, or an outside company?",
   "We're "+CO+" - a local crew handling janitorial, office, and floor care for businesses "+NEAR+".",
   "{If you're open to it, I'd be glad to put together a free quote.|Happy to put a free quote together if you'd like.} What's a good day to take a quick look?")),
 ("{{#if informalIndustry}}Cleaning for {{informalIndustry}}{{else}}Your space{{/if}}", body(GREET,
   "I run a local commercial cleaning company and wanted to reach out - we clean for a few businesses "+NEAR+".",
   "We handle nightly and weekly janitorial: restrooms, entrances, floors, and common areas, on a schedule that fits your team.",
   "{Can I put together a free quote for "+IND+"?|Mind if I send over a quick quote?}")),
 ("{a cleaner space|janitorial that shows|keeping it sharp}", body(GREET,
   "the details are what people notice - restrooms, entrances, and floors - and they're the first thing to slip with the wrong cleaner.",
   "We're "+CO+" - janitorial and floor care for businesses around "+AREA+".",
   "{Happy to walk the space and put a free quote together.|I'd be glad to swing by for a free quote.} What day works?")),
 ("{office cleaning|nightly janitorial|commercial cleaning}", body(GREET,
   "quick note from "+CO+" - we keep offices, clinics, and retail spaces around "+AREA+" clean and presentable.",
   "Same crew every visit, a clear scope, and someone who actually answers the phone.",
   "{Want a free quote for "+IND+"?|Can I put a number together for your space?}")),
 ("{{#if informalAddress}}Cleaning in {{informalAddress}}{{else}}Commercial cleaning{{/if}}", body(GREET,
   "reaching out from "+CO+" - janitorial, office cleaning, and floor care around "+AREA+".",
   "Most businesses we take on had a cleaner slowly slip - missed nights, rotating crews. We keep it consistent.",
   "{Could I put together a free quote?|Happy to send a free quote - what day's good?}")),
 ("{your janitorial|your cleaning|keeping your building clean}", body(GREET,
   "wanted to introduce ourselves - we're a local commercial cleaning company working "+NEAR+".",
   "Janitorial, day porter, restrooms, floors, and common areas, nightly or weekly.",
   "{The quote's free - what day works to take a look?|Happy to send a free quote - just let me know a good day.}")),
]
CHECKIN=[
 ("", body(GREET,
   "following up on my note. Whether you've got a cleaner now or handle it in-house, it's usually worth a quick comparison - especially on the details that get missed, like restrooms, entrances, and floors.",
   "We build the plan around your schedule, so it's no disruption to your team.",
   "{Want me to put together a quote?|Should I send a quick number?} I'd just need to see the space.")),
 ("", body(GREET,
   "circling back - most owners are surprised how much sharper the space looks once the details are handled consistently.",
   "I'd be glad to walk "+IND+" and put a free quote together.",
   "{Does this week or next work better?|What day's good for a quick look?}")),
 ("", body(GREET,
   "no rush on this - just checking whether commercial cleaning is on your radar for "+IND+".",
   "If it's easier, I can send a ballpark based on your square footage so you have it on file for whenever you're ready.",
   "What's the best address for me to look at?")),
 ("", body(GREET,
   "wanted to follow up once more. We're already cleaning for a handful of businesses around "+AREA+", and I'd love to do the same for yours.",
   "{The quote's free|No cost for the walkthrough} - just say the word and I'll stop by.")),
 ("", body(GREET,
   "checking back in - if the timing's better down the road, happy to line up a walkthrough whenever works.",
   "{Want me to put a quick quote together?|Should I send over a free quote?}")),
]
CLOSE=[
 ("", body(GREET,
   "I'll leave it here so I'm not crowding your inbox.",
   "Whenever the cleaning could use a fresh set of eyes - nightly janitorial, floors, or a one-time deep clean - just reply and I'll get you a free quote.")),
 ("", body(GREET,
   "last note from me for now.",
   "If commercial cleaning ever comes up for "+IND+", reply here and I'll take care of it - no pressure either way.")),
 ("", body(GREET,
   "I'll step back for now so I'm not filling your inbox.",
   "The door's open whenever you want a free quote on janitorial or floor care.")),
]
FINAL=[
 ("", body(GREET,
   "one last note - if now's not the time, no worries at all.",
   "Keep "+CO+" in mind whenever the cleaning needs handling. We're local and quick to get back to you.")),
 ("", body(GREET,
   "wrapping up here. Whenever you're ready for a walkthrough - or just want a number on file - reply and I'll help.")),
 ("", body(GREET,
   "closing the loop for now. Anytime your space could use more reliable cleaning, we're a quick reply away - free quote, no pressure.")),
]
PLAN=[(1,INTRO),(4,CHECKIN),(7,INTRO),(8,CHECKIN),(8,INTRO),(8,CHECKIN),(8,CLOSE),(8,FINAL)]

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
    t=t.replace("{{first_name}}","Dana").replace("{{informalIndustry}}","clinic").replace("{{informalAddress}}","Schaumburg")
    t=t.replace("%sender-firstname%","Joel").replace("%sender-name%","Joel Klopstein")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

def build():
    seqs=[]
    for i,(delay,pool) in enumerate(PLAN):
        vars=[{"variant_label":chr(65+j),"subject":subj,"email_body":bod} for j,(subj,bod) in enumerate(pool)]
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
