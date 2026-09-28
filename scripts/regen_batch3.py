#!/usr/bin/env python3
"""Deepen 3 thin campaigns to 8 steps + ~34 spintax-rich variants (intro/check-in families +
breakup + final), modeled on our low-bounce, high-reply templates. Tailored per vertical:
  3773527  Fully Promoted Arbutus - Branded Apparel & Promo (Nick Swearingen)  [promo products]
  3772740  We'll Do It Cleaning - Commercial Businesses (LaCanne Herndon)       [commercial cleaning]
  3772741  We'll Do It Cleaning - PM/RE (Move-In/Out) (LaCanne Herndon)         [make-readies/turnovers]
Flat spintax only; merge tags in spintax OK; no {{#if}} conditionals inside spintax groups.
Run: python3 regen_batch3.py [--deploy]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
GREET='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},|Hello {{first_name}},|{{first_name}},}{{else}}{Hi there,|Hey there,|Hello,}{{/if}}'
def sig(*lines):
    s=BR+D("{Best,|Thanks,|Talk soon,|Appreciate it,}")
    for ln in lines: s+=D(ln)
    return s
def mk(sigblock):
    def body(*paras):
        return "".join((BR if i else "")+D(p) for i,p in enumerate(paras))+sigblock
    return body

# ================= 1) FULLY PROMOTED ARBUTUS (promo products) =================
FP_CO="Fully Promoted Arbutus"
FP_GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the Baltimore area{{/if}}'
FP_NEAR='{{#if informalAddress}}around {{informalAddress}}{{else}}nearby{{/if}}'
FP_TEAM='{{#if informalIndustry}}your {{informalIndustry}} team{{else}}your team{{/if}}'
fb=mk(sig("Nick Swearingen",FP_CO))
FP_INTRO=[
 ("{branded apparel for your team|custom apparel & promo|your company apparel}", fb(GREET,
   "who handles the branded apparel and promo for "+FP_TEAM+" right now - uniforms, safety gear, trade-show swag?",
   "I run the local Fully Promoted here in "+FP_GEO+" - custom apparel, embroidery and screen print, safety gear, giveaways, and online company stores.",
   "{Can I put together a few ideas and a quick quote?|Happy to send some options and a quote if you'd like.}")),
 ("{{#if informalIndustry}}Apparel for {{informalIndustry}}{{else}}Your team's gear{{/if}}", fb(GREET,
   "reaching out from "+FP_CO+" - we outfit local teams "+FP_NEAR+" with branded apparel and promo products.",
   "Most teams we take on were juggling a few vendors for uniforms, swag, and safety gear. We pull it under one roof so reorders are simple and branding stays consistent.",
   "{What's next on your list? I'll put a quote together.|Want me to send some options for your team?}")),
 ("{one vendor for your gear|reorders made easy|your branded gear}", fb(GREET,
   "one thing clients tell us they like - we keep your logo, colors, and sizes on file, so a reorder is a two-minute email instead of starting from scratch.",
   "Uniforms, safety apparel, trade-show giveaways, and company stores - all in one place.",
   "{Want me to send over some options?|Happy to put a quick quote together.}")),
 ("{uniforms & branded gear|safety apparel|trade-show swag}", fb(GREET,
   "quick note from "+FP_CO+" - we handle uniforms, safety apparel, and branded gear for businesses around "+FP_GEO+".",
   "Whether it's outfitting a crew, gearing up for a trade show, or a company store for your staff, we make it easy.",
   "{Can I put a quote together?|Want me to send some ideas?}")),
 ("{{#if informalAddress}}Branded gear in {{informalAddress}}{{else}}Custom apparel & promo{{/if}}", fb(GREET,
   "I'm local here in "+FP_GEO+" and wanted to introduce Fully Promoted - custom apparel and promotional products for teams like yours.",
   "Embroidery, screen print, safety gear, giveaways, and online stores - one point of contact, easy reorders.",
   "{Happy to send options and a quote - what are you ordering next?|Want me to put a few ideas together?}")),
 ("{your uniforms|company apparel|gearing up your team}", fb(GREET,
   "wanted to reach out - we outfit a lot of local teams "+FP_NEAR+" with branded apparel, safety gear, and promo.",
   "If you order apparel a couple times a year or use safety and branded gear, we can make the reorders painless.",
   "{Want a quick quote?|Can I send over some options?}")),
]
FP_CHECK=[
 ("", fb(GREET,
   "following up on my note. If you've got a trade show, a new-hire wave, or a uniform refresh coming up, now's a good time to get ahead of it.",
   "{Want me to put a quote together?|Should I send some options?}")),
 ("", fb(GREET,
   "circling back - most teams don't realize how much easier reorders get once we've got your logo and sizes on file. The first order is the only heavy lift.",
   "Happy to set that up for "+FP_TEAM+". {What would you order first?|Want to start with a quick quote?}")),
 ("", fb(GREET,
   "no rush - just checking whether branded apparel or promo is on your radar for "+FP_TEAM+".",
   "If it's easier, I can send a quick catalog and some ballpark pricing so you have it on file.",
   "What's the best way to get you a few options?")),
 ("", fb(GREET,
   "wanted to follow up once more. We already handle apparel and promo for a number of businesses around "+FP_GEO+" - safety gear, uniforms, and trade-show swag.",
   "Happy to share ideas and pricing for your team - no pressure either way.")),
]
FP_CLOSE=[
 ("", fb(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever you need branded gear - uniforms, safety apparel, trade-show swag, or a company store - just reply and I'll put some options together.")),
 ("", fb(GREET,"last note from me for now.",
   "If apparel or promo ever comes up for "+FP_TEAM+", reply here and I'll take care of it - no pressure either way.")),
]
FP_FINAL=[
 ("", fb(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+FP_CO+" in mind whenever the team needs gear. Local, quick to quote, and easy to reorder from.")),
 ("", fb(GREET,"closing the loop for now.",
   "Anytime you need apparel or promo, we're a quick reply away - options and a quote, no pressure.")),
]

# ================= 2) WE'LL DO IT - COMMERCIAL (cleaning) =================
WD_CO="We'll Do It Cleaning"
WD_GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}'
WD_NEAR='{{#if informalAddress}}around {{informalAddress}}{{else}}in the area{{/if}}'
WD_IND='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your building{{/if}}'
wb=mk(sig("LaCanne Herndon",WD_CO))
WC_INTRO=[
 ("{commercial cleaning|your cleaning service|keeping your space clean}", wb(GREET,
   "who takes care of the commercial cleaning for "+WD_IND+" right now - in-house, or an outside company?",
   "We're "+WD_CO+" - a local crew handling janitorial, office, and floor care for businesses "+WD_NEAR+".",
   "{If you're open to it, I'd be glad to put together a free quote.|Happy to put a free quote together if you'd like.} What's a good day to take a quick look?")),
 ("{{#if informalIndustry}}Cleaning your {{informalIndustry}}{{else}}Your space{{/if}}", wb(GREET,
   "I run a local commercial cleaning company and wanted to reach out - we clean for a few businesses "+WD_NEAR+".",
   "Nightly and weekly janitorial: restrooms, entrances, floors, and common areas, on a schedule that fits your team.",
   "{Can I put together a free quote?|Mind if I send over a quick quote?}")),
 ("{a cleaner space|janitorial that shows|keeping it sharp}", wb(GREET,
   "the details are what people notice - restrooms, entrances, and floors - and they're the first to slip with the wrong cleaner.",
   "We're "+WD_CO+" - janitorial and floor care for businesses "+WD_NEAR+".",
   "{Happy to walk the space and put a free quote together.|I'd be glad to swing by for a free quote.} What day works?")),
 ("{office cleaning|nightly janitorial|commercial cleaning}", wb(GREET,
   "quick note from "+WD_CO+" - we keep offices, clinics, and retail spaces clean and presentable "+WD_NEAR+".",
   "Same crew every visit, a clear scope, and someone who actually answers the phone.",
   "{Want a free quote?|Can I put a number together for your space?}")),
 ("{{#if informalAddress}}Cleaning in {{informalAddress}}{{else}}Commercial cleaning{{/if}}", wb(GREET,
   "reaching out from "+WD_CO+" - janitorial, office cleaning, and floor care "+WD_NEAR+".",
   "Most businesses we take on had a cleaner slowly slip - missed nights, rotating crews. We keep it consistent.",
   "{Could I put together a free quote?|Happy to send a free quote - what day's good?}")),
 ("{your janitorial|your cleaning|keeping your building clean}", wb(GREET,
   "wanted to introduce ourselves - we're a local commercial cleaning company working "+WD_NEAR+".",
   "Janitorial, day porter, restrooms, floors, and common areas, nightly or weekly.",
   "{The quote's free - what day works to take a look?|Happy to send a free quote - just let me know a good day.}")),
]
WC_CHECK=[
 ("", wb(GREET,
   "following up on my note. Whether you've got a cleaner now or handle it in-house, it's worth a quick comparison - especially on the details that get missed, like restrooms, entrances, and floors.",
   "We build the plan around your schedule, so it's no disruption to your team.",
   "{Want me to put together a quote?|Should I send a quick number?}")),
 ("", wb(GREET,
   "circling back - most owners are surprised how much sharper a space looks once the details are handled consistently.",
   "I'd be glad to walk "+WD_IND+" and put a free quote together.",
   "{Does this week or next work better?|What day's good for a quick look?}")),
 ("", wb(GREET,
   "no rush - just checking whether commercial cleaning is on your radar for "+WD_IND+".",
   "If it's easier, I can send a ballpark based on your square footage so you have it on file.",
   "What's the best address for me to look at?")),
 ("", wb(GREET,
   "wanted to follow up once more. We're already cleaning for a handful of businesses "+WD_NEAR+", and I'd love to do the same for yours.",
   "{The quote's free|No cost for the walkthrough} - just say the word and I'll stop by.")),
]
WC_CLOSE=[
 ("", wb(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever the cleaning could use a fresh set of eyes - nightly janitorial, floors, or a one-time deep clean - just reply and I'll get you a free quote.")),
 ("", wb(GREET,"last note from me for now.",
   "If commercial cleaning ever comes up for "+WD_IND+", reply here and I'll take care of it - no pressure either way.")),
]
WC_FINAL=[
 ("", wb(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+WD_CO+" in mind whenever the cleaning needs handling. Local, reliable, and quick to get back to you.")),
 ("", wb(GREET,"closing the loop for now.",
   "Anytime your space could use more reliable cleaning, we're a quick reply away - free quote, no pressure.")),
]

# ================= 3) WE'LL DO IT - PM/RE (Move-In/Out) =================
WD_UNITS='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your units{{/if}}'
WM_INTRO=[
 ("{turnover cleaning|move-in / move-out cleans|unit turnovers|make-readies}", wb(GREET,
   "who's handling your move-out / make-ready cleans right now - in-house, or an outside crew?",
   "I run "+WD_CO+", a local crew that handles move-in / move-out cleans for property managers and owners "+WD_NEAR+" - so units show well and turn fast.",
   "{Can I put together turnover pricing for you?|Happy to send a make-ready price list if you'd like.}")),
 ("{rent-ready, faster|quick turns|your make-readies}", wb(GREET,
   "one thing managers tell us they like - we're set up for quick turns, so a unit can be rent-ready the same week it's vacated. No chasing a crew last minute.",
   "Full make-ready: kitchens, baths, floors, and windows, on your schedule.",
   "{Want a make-ready quote?|Worth a quick price list for your turns?}")),
 ("{{#if informalIndustry}}Turnovers for {{informalIndustry}}{{else}}Your unit turnovers{{/if}}", wb(GREET,
   "reaching out from "+WD_CO+" - we handle turnovers and make-readies for property teams "+WD_NEAR+".",
   "We close the gap between move-out and the next showing, so vacancies don't sit.",
   "{Can I put turnover pricing together?|Mind if I send a make-ready price list?}")),
 ("{no gap between tenants|make-ready cleaning|turn your units faster}", wb(GREET,
   "quick note from "+WD_CO+" - move-in / move-out cleaning for property managers and owners.",
   "Kitchens, baths, floors, windows, and a final detail so the unit shows like new for the next tenant.",
   "{Want me to put together turnover pricing?|Happy to send a quick price list.}")),
 ("{{#if informalAddress}}Turnover cleaning in {{informalAddress}}{{else}}Make-ready cleaning{{/if}}", wb(GREET,
   "I run a local cleaning company that specializes in make-readies for property teams "+WD_NEAR+".",
   "Same crew, quick turns, and a consistent standard across every unit, so you're not re-checking our work.",
   "{Could I put together turnover pricing?|Happy to send a make-ready price list - what works?}")),
 ("{your turnovers|between-tenant cleans|make-readies handled}", wb(GREET,
   "wanted to introduce ourselves - we handle move-in / move-out cleans (and recurring common-area cleaning) for property managers "+WD_NEAR+".",
   "One crew for turnovers and common areas, so it's one less vendor to manage.",
   "{Want turnover pricing?|Can I send a quick price list for your units?}")),
]
WM_CHECK=[
 ("", wb(GREET,
   "following up on the turnover cleaning. We handle the full make-ready - kitchens, baths, floors, and windows - on your schedule, so there's no gap between move-out and the next showing.",
   "{Want me to send a make-ready price list?|Should I put together turnover pricing?}")),
 ("", wb(GREET,
   "circling back - managers tell us the biggest win is speed: a unit cleaned and photo-ready the same week it's vacated keeps vacancies short.",
   "Happy to line up turnovers across "+WD_UNITS+". {Does this week or next work to talk?|What's a good time?}")),
 ("", wb(GREET,
   "no rush - just checking whether make-ready / turnover cleaning is on your radar for "+WD_UNITS+".",
   "If it's easier, I can send a per-unit price range so you have it on file for the next turn.",
   "How many turns do you run in a typical month?")),
 ("", wb(GREET,
   "wanted to follow up once more. We're already handling turnovers and recurring cleans for a few property teams "+WD_NEAR+", and I'd love to do the same for you.",
   "{The price list's free|No cost to talk it through} - just say the word.")),
]
WM_CLOSE=[
 ("", wb(GREET,"I'll leave it here so I'm not crowding your inbox.",
   "Whenever you've got a unit turning over and need it cleaned and ready to show, just reply and I'll take care of it.")),
 ("", wb(GREET,"last note from me for now.",
   "If turnover or make-ready cleaning ever comes up for "+WD_UNITS+", reply here and I'll get you pricing - no pressure either way.")),
]
WM_FINAL=[
 ("", wb(GREET,"one last note - if now's not the time, no worries at all.",
   "Keep "+WD_CO+" in mind for your turnovers. Local, reliable, and quick to respond when a unit vacates.")),
 ("", wb(GREET,"closing the loop for now.",
   "Anytime you need units turned fast between tenants, we're a quick reply away - make-ready pricing, no pressure.")),
]

CAMPAIGNS=[
 (3773527,"Fully Promoted - Branded Apparel & Promo",FP_INTRO,FP_CHECK,FP_CLOSE,FP_FINAL),
 (3772740,"We'll Do It - Commercial",WC_INTRO,WC_CHECK,WC_CLOSE,WC_FINAL),
 (3772741,"We'll Do It - PM/RE (Move-In/Out)",WM_INTRO,WM_CHECK,WM_CLOSE,WM_FINAL),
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
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","office").replace("{{informalAddress}}","town")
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
    print("validation:", "PASS" if not probs else probs[:8])
    for cid,lbl,i,c,cl,f in CAMPAIGNS:
        s=steps_for(i,c,cl,f); nv=sum(len(x['seq_variants']) for x in s)
        print(f"  {cid} {lbl}: {len(s)} steps, {nv} variants")
    for cid,lbl,i,c,cl,f in CAMPAIGNS:
        print("="*60,f"\n{lbl} — STEP 1 sample:\n"+render(i[0][1]))
    if "--deploy" in sys.argv and not probs:
        for cid,lbl,i,c,cl,f in CAMPAIGNS:
            code,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":steps_for(i,c,cl,f)})
            time.sleep(2)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences"); seq=seq or []
            nv=sum(len(x.get('sequence_variants') or []) for x in seq)
            print(f"deploy {cid} {lbl}: {code} -> {len(seq)} steps, {nv} variants")
            time.sleep(1)
    else: print("\n(dry run - pass --deploy)")
