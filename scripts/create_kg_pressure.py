#!/usr/bin/env python3
"""Kitchen Guard (Kenneth Cox) — COH2-173951. Two NEW commercial pressure-washing campaigns:
  1  Industrial / Fleet   -> industrial plants, warehouses, distribution, loading docks, truck fleets
  2  Broader Commercial   -> storefronts, offices, retail centers, sidewalks/entryways, parking lots
Sequences modeled on our proven pressure-washing template (Rolling Suds / En's Manchester) — short,
neighborly "I was in the area and noticed your exterior" opener, soft walkthrough+quote CTA, spintax,
spam-word clean (no "free"). Names rotate via %sender-firstname%; brand: Kitchen Guard. DRAFTED,
pending the client's template approval (recommended templates due 08/11, launch ~08/13).

Run:  python3 create_kg_pressure.py [--create]
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
CITY='{{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}'
CITYAREA='{{#if informalAddress}}the {{informalAddress}} area{{else}}the area{{/if}}'
SIG=BR+D("{Best,|Thanks,|Talk soon,}")+D("%sender-firstname%")+D("Kitchen Guard")
PS=BR+D("P.S. The walkthrough and quote are on us - just send a day that works.")
def body(*paras,ps=False):
    h="".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG
    return h+PS if ps else h

INDUSTRIAL=[
 {"d":1,"subj":"{Your facility's exterior|Pressure washing for your plant|A quick note on your building|Exterior & fleet cleaning}",
  "body":body(
    G1+" - I was out near your facility and noticed the exterior and loading areas could use a wash.",
    "We're a commercial pressure washing company working with industrial and fleet businesses around "+CITYAREA+" - building exteriors, concrete and loading docks, dumpster pads, heavy equipment, and truck fleets.",
    "Would it help if I stopped by for a quick walkthrough and quote?", ps=True)},
 {"d":3,"subj":"",
  "body":body(
    G2+" just following up on my note.",
    "For industrial sites and fleets, grime and grease build up slowly - loading docks, concrete, and trucks - until it's the first thing a client or auditor notices.",
    "Happy to take a quick look and put a number together. What day works?")},
 {"d":4,"subj":"{One crew for the whole site|Keeping your facility sharp|Your loading docks & fleet}",
  "body":body(
    G2+" one more note - we knock out the whole site in a single visit: building, concrete, docks, and fleet, so you're not lining up different vendors.",
    "Want me to swing by and put together that quote?")},
 {"d":4,"subj":"",
  "body":body(
    G2+" like I mentioned, we already keep a few plants and fleet yards around "+CITY+" looking sharp.",
    "Happy to do the same for yours - the walkthrough and quote are on me. What day's good?")},
 {"d":5,"subj":"",
  "body":body(
    G2+" I'll leave it here so I'm not filling your inbox.",
    "Whenever the facility or fleet needs a wash - building, concrete, docks, or trucks - just reply and I'll stop by.")},
]
COMMERCIAL=[
 {"d":1,"subj":"{Your building's exterior|Commercial pressure washing|A quick note on your storefront|Exterior cleaning}",
  "body":body(
    G1+" - I was in the area and noticed your building's exterior could use some attention.",
    "We're a commercial pressure washing company serving "+CITYAREA+" - building washing, storefronts, sidewalks and entryways, dumpster pads, and parking lots.",
    "Would it help if I stopped by for a quick walkthrough and quote?", ps=True)},
 {"d":3,"subj":"",
  "body":body(
    G2+" just following up on my note.",
    "The exterior stuff - storefront, sidewalks, entryways - builds up slowly, so it's easy to miss until it's obvious to everyone walking in.",
    "Happy to take a quick look and get you a number. What day works?")},
 {"d":4,"subj":"{A cleaner entrance|Keeping your storefront sharp|Your building}",
  "body":body(
    G2+" one more note - we handle the whole exterior in one visit: building, walkways, entryways, and lot, so it always looks right for your customers.",
    "Want me to stop by and put together that quote?")},
 {"d":4,"subj":"",
  "body":body(
    G2+" like I mentioned, we're already keeping a few businesses around "+CITY+" looking sharp out front.",
    "Happy to do the same for yours - the walkthrough and quote are on me. What day's good?")},
 {"d":5,"subj":"",
  "body":body(
    G2+" I'll leave it here so I'm not filling your inbox.",
    "Whenever your exterior needs a refresh - building, sidewalks, entryways, or lot - just reply and I'll stop by.")},
]
CAMPAIGNS=[
 ("Kitchen Guard (Kenneth Cox) - Commercial Pressure Washing (Industrial / Fleet)", INDUSTRIAL, 150),
 ("Kitchen Guard (Kenneth Cox) - Commercial Pressure Washing (Broader Commercial)", COMMERCIAL, 150),
]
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
    t=t.replace("{{first_name}}","Mike").replace("{{informalAddress}}","Dayton").replace("%sender-firstname%","Kenneth")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    SPAM=("free","guarantee","discount","save","cheap","act now","limited time","risk-free","no obligation")
    probs=[]
    for nm,steps,_ in CAMPAIGNS:
        for i,s in enumerate(steps):
            for fld in ("subj","body"):
                if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"{nm} S{i+1} {fld} nested")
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
            print(f"\ncreate {nm}: {c} id={cid}")
            if not cid: continue
            ids.append((nm,cid))
            seqp=[{"seq_number":i+1,"seq_delay_details":{"delay_in_days":s["d"]},
                   "seq_variants":[{"variant_label":"A","subject":s["subj"],"email_body":s["body"]}]} for i,s in enumerate(steps)]
            c2,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":seqp}); print(f"  sequences: {c2}")
            sch={"timezone":TZ,"days_of_the_week":[1,2,3,4,5],"start_hour":"08:00","end_hour":"18:00",
                 "min_time_btw_emails":15,"max_new_leads_per_day":cap}
            c3,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  schedule: {c3}")
            time.sleep(1)
        print("\n=== CREATED CAMPAIGN IDS ===")
        for nm,cid in ids: print(f"{cid}  {nm}")
    else: print("\n(dry run - pass --create)")
