#!/usr/bin/env python3
"""Stonewall (Jeff DeMarey) — tailor Jeff's template PER CAMPAIGN audience while keeping
his voice/structure/phrasings (Email 1 x4 variants + 2 same-thread follow-ups, "quick
comparison", garagekeepers, "when did you last have your shop's coverage reviewed?", his
signatures, light spintax).

  3541152 Collector Car Businesses -> collector car businesses / restoration shops / dealers
  3541153 Auto Repair & Body Shops -> auto repair & body shops / garage liability
  3541154 Auto Detailing Shops     -> detailing shops / customers' vehicles in your care

Reuses existing step/variant ids (3 steps: step1=4 variants, steps 2-3 = follow-ups).

Run:  python3 stonewall_tailored.py            # validate + preview
      python3 stonewall_tailored.py --deploy    # apply per-campaign
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
O='{{#if first_name}}{{first_name}}{{else}}Hi there{{/if}} - '
SIG_A="<div>Best,</div><div>Jeff DeMarey</div><div>Stonewall Insurance Group Inc</div>"
SIG_B="<div>Jeff</div><div>Stonewall Insurance Group Inc</div>"
SIG_C="<div>Best,</div><div>Jeff</div><div>Stonewall Insurance Group Inc.</div>"
SIG_D="<div>Best,</div><div>Jeff</div><div>Stonewall Insurance Group</div>"
SIG_F1="<div>{Best,|Best regards,}</div><div>Jeff</div><div>Stonewall Insurance Group, Inc.</div>"
SIG_F2="<div>{Best,|Best regards,}</div><div>Jeff DeMarey</div><div>Stonewall Insurance Group Inc</div>"
def P(paras,sig):
    h=""
    for i,p in enumerate(paras):
        h+=("<div><br></div>" if i>0 else "")+"<div>"+p+"</div>"
    return h+"<div><br></div>"+sig

# --- explicit per-campaign copy (clearer than over-parametrizing) ---
def C(subjA,a1, subjB,b1, subjC,c1, subjD,d1,d2, fu2mid):
    return {
      "E1":[
        (subjA, P([O+"when did you last have your shop's coverage reviewed?", a1,
                   "{Want me to|Happy to} put together a quick comparison against what you have now?"], SIG_A)),
        (subjB, P([O+b1,
                   "The piece most shops miss is garagekeepers – protecting customers' vehicles while they're in your care. We can offer flexible cover on this important item.",
                   "If it's your renewal, call me any time and we can do a review."], SIG_B)),
        (subjC, P([O+"if you're coming up on renewal, or just curious how your rate compares, we can help.", c1,
                   "{Want me to|Happy to} put together a quick comparison?"], SIG_C)),
        (subjD, P([O+d1, d2], SIG_D)),
      ],
      "FU1":("", P([O+"still worth a quick comparison on your shop's coverage?"], SIG_F1)),
      "FU2":("", P([O+f"the thing most {fu2mid} find out too late is a gap in garagekeepers coverage — customers' vehicles in your care.",
                    "Happy to check your current limits and flag anything I feel you're missing."], SIG_F2)),
    }

CAMPAIGNS={
 3541152: C(  # Collector Car
   "collector car shops","We are specialists in insurance for collector car businesses — museums, restoration shops, dealers, and specialty garages.",
   "the collector car side","we handle business insurance for collector car shops.",
   "your restoration shop","We specialize in collector car businesses.",
   "collector car shops","is your collector car business on a true specialty policy, or a generic one?","We specialize in insurance for collector car businesses - happy to run a quick comparison.",
   "collector car shops"),
 3541153: C(  # Auto Repair & Body Shops
   "your repair shop coverage","We specialize in insurance for auto repair and body shops, and the two areas that have to be right are garage liability and garagekeepers.",
   "the garagekeepers side","we handle business insurance for auto repair and body shops.",
   "your repair shop","We specialize in auto repair and body shops.",
   "garage liability & garagekeepers","is your shop on a true garage policy, or mainly relying on general liability?","We specialize in insurance for auto repair and body shops - happy to run a quick comparison.",
   "repair shops"),
 3541154: C(  # Auto Detailing
   "your detail shop coverage","We specialize in insurance for auto detailing shops, where the big exposure is customers' vehicles while they're in your care.",
   "the garagekeepers side","we handle business insurance for auto detailing shops.",
   "your detail shop","We specialize in auto detailing shops.",
   "customer vehicles in your care","is your detail shop properly covered for customers' vehicles, or mainly relying on general liability?","We specialize in insurance for detailing shops - happy to run a quick comparison.",
   "detail shops"),
}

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
def render(t):
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","John"); t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()
def build(cid):
    cfg=CAMPAIGNS[cid]
    _,cur=curl("GET",f"/campaigns/{cid}/sequences"); cur=cur or []
    payload=[]
    s1=cur[0] if cur else {}; vars1=s1.get("sequence_variants") or []
    v1=[]
    for j,(subj,body) in enumerate(cfg["E1"]):
        vv={"variant_label":chr(65+j),"subject":subj,"email_body":body}
        if j<len(vars1) and vars1[j].get("id"): vv["id"]=vars1[j]["id"]
        v1.append(vv)
    st1={"seq_number":1,"seq_delay_details":{"delay_in_days":(s1.get("seq_delay_details") or {}).get("delayInDays",1)},"seq_variants":v1}
    if s1.get("id"): st1["id"]=s1["id"]
    payload.append(st1)
    for idx,key in enumerate(["FU1","FU2"],start=1):
        subj,body=cfg[key]
        st=cur[idx] if idx<len(cur) else None
        v0=(st.get("sequence_variants") or [{}])[0] if st else {}
        vv={"variant_label":"A","subject":subj,"email_body":body}
        if v0.get("id"): vv["id"]=v0["id"]
        step={"seq_number":idx+1,"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",5) if st else 5},"seq_variants":[vv]}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload

if __name__=="__main__":
    probs=[]
    for cid,cfg in CAMPAIGNS.items():
        for subj,body in cfg["E1"]+[cfg["FU1"],cfg["FU2"]]:
            if nested(body) or "}}}" in body: probs.append(f"{cid} nested")
            if "David" in body: probs.append(f"{cid} David")
    print("validation:", "PASS" if not probs else probs)
    for cid in CAMPAIGNS:
        print("#"*58,f"\n# {cid}")
        cfg=CAMPAIGNS[cid]
        for j,(subj,body) in enumerate(cfg["E1"]):
            print(f"\n-- E1{chr(65+j)} subj: {render(subj)}"); print(render(body))
        for key in ["FU1","FU2"]:
            print(f"\n-- {key} (reply):"); print(render(cfg[key][1]))
        break  # preview first campaign only
    if "--deploy" in sys.argv and not probs:
        for cid in CAMPAIGNS:
            c,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid)})
            time.sleep(1.5)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences"); seq=seq or []
            print(f"deploy {cid}: {c} -> {len(seq)} steps {[len(s.get('sequence_variants') or []) for s in seq]}")
            time.sleep(0.6)
    else: print("\n(dry run)")
