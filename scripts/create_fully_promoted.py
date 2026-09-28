#!/usr/bin/env python3
"""Onboard Fully Promoted Arbutus (Nick Swearingen, COH2-173941) — Modern Edge whitelabel.
NOT cleaning — this is a branded-apparel / promotional-products franchise (uniforms, safety apparel,
embroidery/screen print, trade-show swag, company stores). 1 campaign, Baltimore/Arbutus MD area.
Sequence structure modeled on our lowest-bounce, well-performing cadence (Cactus Ridge 0.69% bounce
/ Here's Your Shine 7.2% reply) with promo-products content. Signature: Nick Swearingen. DRAFTED.

Run:  python3 create_fully_promoted.py [--create]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
CO="Fully Promoted Arbutus"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the Baltimore area{{/if}}'
IND='{{#if informalIndustry}}teams like your {{informalIndustry}}{{else}}construction, healthcare, and professional teams{{/if}}'
SIG=BR+D("{Best,|Thanks,|Talk soon,}")+D("Nick Swearingen")+D(CO)
def body(greet,*paras):
    h=D(greet)
    for p in paras: h+=BR+D(p)
    return h+SIG

STEPS=[
 {"d":1,"subj":"{Branded apparel for your team|Custom apparel & promo|Your company apparel|Uniforms & branded gear}",
  "body":body(G1,
    "I run the local Fully Promoted here in "+GEO+" - we handle custom branded apparel and promotional products for "+IND+": uniforms, safety apparel, embroidered and screen-printed gear, trade-show giveaways, and online company stores.",
    "Can I put together a few ideas and a quick quote for your team?")},
 {"d":3,"subj":"",
  "body":body(G2,
    "wanted to follow up on my note. Most teams we take on were juggling a few different vendors for uniforms, swag, and safety gear - we pull it under one roof so reorders are simple and the branding stays consistent.",
    "Happy to put a quick quote together - what's next on your list?")},
 {"d":4,"subj":"{One vendor for all your gear|Reorders made easy|Your branded gear}",
  "body":body(G2,
    "one thing clients tell us they like - we keep your logo, colors, and sizes on file, so a reorder is a two-minute email instead of starting from scratch every time.",
    "Want me to send some options for your team?")},
 {"d":4,"subj":"",
  "body":body(G2,
    "like I mentioned, we already handle apparel and promo for a number of businesses around "+GEO+" - safety gear, uniforms, and trade-show swag.",
    "Happy to share ideas and pricing for your team - no pressure either way.")},
 {"d":5,"subj":"",
  "body":body(G2,
    "I'll leave it here for now. Whenever you've got a uniform order, a trade show coming up, or need branded gear for the team, keep "+CO+" in mind. Local, quick to quote, and easy to reorder from.")},
]
CAMPAIGNS=[("Fully Promoted Arbutus (Nick Swearingen) - Branded Apparel & Promo Products", STEPS, 120)]
TZ="America/New_York"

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
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","contracting crew").replace("{{informalAddress}}","Arbutus")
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
            sch={"timezone":TZ,"days_of_the_week":[1,2,3,4,5],"start_hour":"09:00","end_hour":"17:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            print(f"\n=== CREATED: {cid}  {nm}")
    else: print("\n(dry run - pass --create)")
