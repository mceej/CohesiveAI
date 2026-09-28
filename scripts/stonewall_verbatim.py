#!/usr/bin/env python3
"""Stonewall (Jeff DeMarey) — deploy Jeff's provided template VERBATIM across all 3
campaigns (3541152 / 3541153 / 3541154) with only light spintax.

Uses his exact copy from the ticket comment: Email 1 (variants A-D) + 2 same-thread
follow-ups = 3 steps. Only objective errors corrected (per COH2-173332):
  - Follow-up 1 was signed "David" -> "Jeff"
  - "anything thing" -> "anything"; "coverage-" -> "coverage —"
  - "restoration shops Car dealers -" -> "restoration shops, and car dealers"
  - "classic-car Shops" -> "classic-car shops"; "Group,Inc." -> "Group, Inc."
Term/phrasing kept as Jeff wrote it (classic-car etc.). Reduces the campaigns from 7
steps back to Jeff's 3, reusing existing step/variant ids (steps 4-5 dropped).

Run:  python3 stonewall_verbatim.py            # validate + preview
      python3 stonewall_verbatim.py --deploy    # apply to all 3 in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
CIDS=[3541152,3541153,3541154]
O='{{#if first_name}}{{first_name}}{{else}}Hi there{{/if}} - '   # Jeff's "Name -" opener

# Email 1 — 4 variants (subject, body). Light spintax only.
E1=[
 ("classic car shops",
  f"<div>{O}when did you last have your shop's coverage reviewed?</div><div><br></div>"
  "<div>We are specialists in insurance for collector car businesses, museums, restoration shops, and car dealers.</div><div><br></div>"
  "<div>{Want me to|Happy to} put together a quick comparison against what you have now?</div><div><br></div>"
  "<div>Best,</div><div>Jeff DeMarey</div><div>Stonewall Insurance Group Inc</div>"),
 ("the classic car side",
  f"<div>{O}we handle business insurance for classic-car shops.</div><div><br></div>"
  "<div>The piece most shops miss is garagekeepers – protecting customers' collector vehicles while they're in your care. We can offer flexible cover on this important item.</div><div><br></div>"
  "<div>If it's your renewal, call me any time and we can do a review.</div><div><br></div>"
  "<div>Jeff</div><div>Stonewall Insurance Group Inc</div>"),
 ("your repair shop",
  f"<div>{O}if you're coming up on renewal, or just curious how your rate compares, we can help.</div><div><br></div>"
  "<div>We specialize in classic-car businesses.</div><div><br></div>"
  "<div>{Want me to|Happy to} put together a quick comparison?</div><div><br></div>"
  "<div>Best,</div><div>Jeff</div><div>Stonewall Insurance Group Inc.</div>"),
 ("classic car shops",
  f"<div>{O}is your classic-car business on a specialty policy, or a generic one?</div><div><br></div>"
  "<div>We specialize in insurance for classic-car businesses - happy to run a quick comparison.</div><div><br></div>"
  "<div>Best,</div><div>Jeff</div><div>Stonewall Insurance Group</div>"),
]
# Follow-ups (same thread, no subject)
FU1=("",
  f"<div>{O}still worth a quick comparison on your shop's coverage?</div><div><br></div>"
  "<div>{Best,|Best regards,}</div><div>Jeff</div><div>Stonewall Insurance Group, Inc.</div>")
FU2=("",
  f"<div>{O}the thing most classic-car shops find out too late is a gap in garagekeepers coverage — customers' vehicles in your care.</div><div><br></div>"
  "<div>Happy to check your current limits and flag anything I feel you're missing.</div><div><br></div>"
  "<div>{Best,|Best regards,}</div><div>Jeff DeMarey</div><div>Stonewall Insurance Group Inc</div>")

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
    t=t.replace("{{first_name}}","John")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()
def build(cid):
    _,cur=curl("GET",f"/campaigns/{cid}/sequences"); cur=cur or []
    payload=[]
    # step 1 -> Email 1 with 4 variants (reuse existing variant ids where available)
    s1=cur[0] if cur else {}
    vars1=s1.get("sequence_variants") or []
    v1=[]
    for j,(subj,body) in enumerate(E1):
        vv={"variant_label":chr(65+j),"subject":subj,"email_body":body}
        if j<len(vars1) and vars1[j].get("id"): vv["id"]=vars1[j]["id"]
        v1.append(vv)
    st1={"seq_number":1,"seq_delay_details":{"delay_in_days":(s1.get("seq_delay_details") or {}).get("delayInDays",1)},"seq_variants":v1}
    if s1.get("id"): st1["id"]=s1["id"]
    payload.append(st1)
    # steps 2,3 -> follow-ups
    for idx,(subj,body) in enumerate([FU1,FU2],start=1):
        st=cur[idx] if idx<len(cur) else None
        v0=(st.get("sequence_variants") or [{}])[0] if st else {}
        vv={"variant_label":"A","subject":subj,"email_body":body}
        if v0.get("id"): vv["id"]=v0["id"]
        step={"seq_number":idx+1,"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",5) if st else 5},"seq_variants":[vv]}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload

if __name__=="__main__":
    allbodies=[b for _,b in E1]+[FU1[1],FU2[1]]
    probs=[]
    for b in allbodies:
        if nested(b) or "}}}" in b: probs.append("nested/triple")
        for bad in ("David","anything thing","Group,Inc",", Inc.,"):
            if bad in b: probs.append(f"leftover '{bad}'")
    print("validation:", "PASS" if not probs else probs)
    print("="*60,"\nVERBATIM PREVIEW (same on all 3 campaigns)")
    for j,(subj,body) in enumerate(E1):
        print(f"\n--- EMAIL 1 · Variant {chr(65+j)} · Subject: {render(subj)}"); print(render(body))
    print(f"\n--- FOLLOW-UP 1 (reply):"); print(render(FU1[1]))
    print(f"\n--- FOLLOW-UP 2 (reply):"); print(render(FU2[1]))
    if "--deploy" in sys.argv and not probs:
        for cid in CIDS:
            c,r=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid)})
            time.sleep(1.5)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences"); seq=seq or []
            nD=sum(len(re.findall(r'\bDavid\b',(v.get('email_body') or ''))) for st in seq for v in (st.get('sequence_variants') or []))
            print(f"deploy {cid}: {c} -> {len(seq)} steps, variants/step={[len(s.get('sequence_variants') or []) for s in seq]}, David={nD}")
            time.sleep(0.6)
    else:
        print("\n(dry run)")
