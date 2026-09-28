#!/usr/bin/env python3
"""Regenerate the two Clean Dream Cleaners "Full Reset" sequences with DIRECT, reply-driving
quote CTAs (COH2-172911 save). Updates copy IN PLACE on the existing step + variant ids.
  3567312  Light Commercial (Full Reset)  -> commercial-business quote CTA
  3567313  RE/PM (Full Reset)              -> property-manager quote CTA
Flat spintax only; %sender-firstname%/%sender-name% + Clean Dream Cleaners signature.

Run:  python3 regen_cleandream.py            # validate + preview
      python3 regen_cleandream.py --deploy    # update both in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
GREET=("{{#if emailType '==' \"personal\"}}{Hi|Hey|Hello} {{first_name}}{{else}}{Hi there|Hello}{{/if}},")
def sig():
    return D("{Thanks|Best|Talk soon}, &nbsp;")+D("%sender-firstname%")+BR+D("%sender-name%")+D("Clean Dream Cleaners")
def body(paras):
    out=D(GREET)+BR
    out+=BR.join(D(p) for p in paras)
    return out+BR+sig()

# ---- Light Commercial (3567312): 5 steps, variants [3,2,2,2,2] ----
LC=[
 {"subs":["Cleaning quote for your {{#if informalIndustry}}{{informalIndustry}}{{else}}business{{/if}}?","Quick cleaning quote?","Can I send you pricing?"],
  "paras":["I run a {commercial cleaning|janitorial} {crew|company} around {{#if informalAddress}}{{informalAddress}}{{else}}the Atlanta area{{/if}}, and I came across {{#if informalIndustry}}your {{informalIndustry}}{{else}}your business{{/if}} while reaching out to a few places nearby.",
    "{Can I put together a quick cleaning quote for you?|Want me to send over pricing for your space?|Can I get you a quote this week?} Just reply and I'll get it right to you - no commitment."]},
 {"subs":["Following up on that quote","Want cleaning pricing?"],
  "paras":["{Following up on my note|Circling back} - {want me to send that cleaning quote?|still happy to put pricing together for you.}",
    "Reply 'yes' and I'll send it over - even a rough number you can compare against what you're paying now."]},
 {"subs":["Your cleaning quote","Pricing for your space"],
  "paras":["Still glad to get you a quote for {{#if informalIndustry}}your {{informalIndustry}}{{else}}your space{{/if}}.",
    "{Just reply and I'll send pricing.|Want me to put a number together?} Takes me a couple minutes."]},
 {"subs":["Quick one","Open to a quote?"],
  "paras":["{Quick one|One more} - are you open to a cleaning quote?",
    "Happy to send a price you can compare against your current setup. Just say the word."]},
 {"subs":["Last note","Whenever you're ready"],
  "paras":["I'll leave it here so I'm not crowding your inbox.",
    "Whenever you'd like a cleaning quote for {{#if informalIndustry}}your {{informalIndustry}}{{else}}your space{{/if}}, just reply and I'll send one over."]},
]
# ---- RE/PM (3567313): 5 steps, variants [3,2,2,2,2] ----
PM=[
 {"subs":["Cleaning quote for your properties?","Quote for your buildings?","Can I send pricing?"],
  "paras":["I run a {commercial cleaning|janitorial} {crew|company} around {{#if informalAddress}}{{informalAddress}}{{else}}the Atlanta area{{/if}} that works with property managers, and I came across {{#if informalIndustry}}your {{informalIndustry}}{{else}}your company{{/if}} while reaching out to a few property teams nearby.",
    "{Can I send you a cleaning quote for your properties?|Want me to put pricing together for your buildings?} One building or all of them, whatever's easiest - just reply and I'll get it to you."]},
 {"subs":["Following up","Cleaning across your properties?"],
  "paras":["{Following up|Circling back} - want a cleaning quote across your properties?",
    "Reply 'yes' and I'll send pricing - one crew, one schedule, easy to compare against your current vendor."]},
 {"subs":["Your cleaning quote","Pricing for your buildings"],
  "paras":["Still glad to quote the cleaning for your {{#if informalIndustry}}{{informalIndustry}}{{else}}properties{{/if}}.",
    "{Just reply and I'll send a number.|Want pricing for one building to start?}"]},
 {"subs":["Quick one","Open to a quote?"],
  "paras":["{Quick one|One more} - are you open to a quote for your buildings?",
    "Happy to send something you can benchmark against what you pay now. Just say the word."]},
 {"subs":["Last note","Whenever you're ready"],
  "paras":["I'll leave it here so I'm not filling your inbox.",
    "Whenever you want a cleaning quote for your properties, just reply and I'll send it over."]},
]
CAMP={3567312:("Light Commercial",LC),3567313:("RE/PM",PM)}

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
def build(cid):
    steps=CAMP[cid][1]
    _,cur=curl("GET",f"/campaigns/{cid}/sequences")
    payload=[]
    for st,cfg in zip(cur,steps):
        b=body(cfg["paras"]); subs=cfg["subs"]
        vs=[]
        for j,v in enumerate(st.get("sequence_variants") or []):
            vs.append({"id":v["id"],"variant_label":v.get("variant_label"),"subject":subs[j%len(subs)],"email_body":b})
        payload.append({"id":st["id"],"seq_number":st["seq_number"],"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",1)},"seq_variants":vs})
    return payload
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}.*?\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=re.sub(r"</div>","\n",t).replace("<div>","").replace("<br>","")
    return t.replace("{{first_name}}","Linda").replace("{{informalIndustry}}","dental office").replace("%sender-firstname%","Dana").replace("%sender-name%","Dana Price").strip()

if __name__=="__main__":
    probs=[]
    for cid in CAMP:
        for st in build(cid):
            for v in st["seq_variants"]:
                for x in (v["subject"],v["email_body"]):
                    if nested(x): probs.append(f"{cid} S{st['seq_number']}{v['variant_label']}: NESTED")
                    if "}}}" in x or "{{{" in x: probs.append(f"{cid} S{st['seq_number']}{v['variant_label']}: triple")
    print("validation:", "PASS" if not probs else probs)
    for cid in CAMP:
        p=build(cid)
        print("="*66,f"\n{cid} {CAMP[cid][0]} -- SEQ1 opener:")
        print(render(p[0]["seq_variants"][0]["email_body"]))
        print("SEQ2 follow-up:"); print(render(p[1]["seq_variants"][0]["email_body"]))
    if "--deploy" in sys.argv and not probs:
        for cid in CAMP:
            c,r=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid)})
            print(f"deploy {cid}: {c} {str(r)[:70]}"); time.sleep(3)
    else:
        print("\n(dry run)")
