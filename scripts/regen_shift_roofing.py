#!/usr/bin/env python3
"""Regenerate Shift (Roofing) - Roofing Companies (Nationwide) 3541435 sequences.
Same offer (Shift books more of the leads roofers already pay for via follow-up +
appointment-setting), but swaps the high-friction "book a call" CTA for direct,
low-friction "reply and I'll send it" asks to lift reply rate. Updates copy in place.

Run:  python3 regen_shift_roofing.py            # validate + preview
      python3 regen_shift_roofing.py --deploy    # update in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"; CID=3541435
GREET='{{#if emailType \'==\' "personal"}}{Hi|Hey|Hello} {{first_name}}{{else}}{Hi|Hey|Hello} there{{/if}}'
SIG="<br><br>{Best|Thanks},<br>%sender-firstname%<br>Shift"

# per step: subjects (empty list = same-thread, no subject) + body (direct reply-driving CTA)
STEPS=[
 {"subs":["the leads you're already paying for","your roofing leads","quick one about follow-up","{{#if informalIndustry}}your {{informalIndustry}}{{else}}your roofing company{{/if}}"],
  "body":GREET+", quick one - most roofing companies we work with have plenty of leads coming in but lose jobs when follow-up slips or the office gets buried. Shift handles the follow-up and appointment-setting around your leads so your crews stay booked."
         "<br><br>Can I send you a 2-minute breakdown of how it works?"+SIG},
 {"subs":[],
  "body":GREET+", following up. The pattern's the same everywhere - a lead comes in, nobody calls fast enough, they hire whoever did. We plug that leak."
         "<br><br>Want the quick version? Just reply 'yes' and I'll send it over."+SIG},
 {"subs":[],
  "body":GREET+", one more from me - no pitch, just a short example of how we've helped roofers stop losing jobs to slow follow-up."
         "<br><br>Want me to send it your way?"+SIG},
 {"subs":[],
  "body":GREET+", I'll leave it here for now. If tightening up your lead follow-up is on the list this year, just reply and I'll send a quick example - takes 2 minutes to skim."+SIG},
]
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
def build():
    _,cur=curl("GET",f"/campaigns/{CID}/sequences")
    payload=[]
    for st,cfg in zip(cur,STEPS):
        subs=cfg["subs"]; vs=[]
        for j,v in enumerate(st.get("sequence_variants") or []):
            subj=subs[j%len(subs)] if subs else ""
            vs.append({"id":v["id"],"variant_label":v.get("variant_label"),"subject":subj,"email_body":cfg["body"]})
        payload.append({"id":st["id"],"seq_number":st["seq_number"],"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",1)},"seq_variants":vs})
    return payload
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}.*?\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    return t.replace("<br>","\n").replace("{{first_name}}","Mike").replace("%sender-firstname%","Dave").strip()
if __name__=="__main__":
    p=build(); probs=[]
    for st in p:
        for v in st["seq_variants"]:
            if nested(v["subject"]) or nested(v["email_body"]): probs.append(f"S{st['seq_number']}{v['variant_label']} nested")
    print("validation:", "PASS" if not probs else probs)
    for st in p:
        print("="*60,f"\nSEQ{st['seq_number']}  subj={st['seq_variants'][0]['subject']!r}")
        print(render(st["seq_variants"][0]["email_body"]))
    if "--deploy" in sys.argv and not probs:
        c,r=curl("POST",f"/campaigns/{CID}/sequences",{"sequences":build()}); print("\ndeploy:",c,str(r)[:70])
    else: print("\n(dry run)")
