#!/usr/bin/env python3
"""Rebuild W&S Quality Cleaning Service - Commercial Businesses (3732134) sequences on the
top-performing Cascade/Cactus Ridge commercial-cleaning template. 6 distinct steps, human
voice, spam-word clean (the free offer is phrased "the walkthrough's on us", not "free"),
%sender-firstname%/%sender-name% sign-off, W&S company, NY-area geo. Reconciles in place
(reuses existing step + variant ids).

Run:  python3 edit_ws_commercial.py            # validate + preview
      python3 edit_ws_commercial.py --deploy    # apply in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"; CID=3732134
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
G1='{{#if emailType \'==\' "personal"}}{Hi {{first_name}},|Hey {{first_name}},}{{else}}{Hi there,|Hey there,}{{/if}}'
G2='{{#if first_name}}Hey {{first_name}},{{else}}Hey there,{{/if}}'
SIG=BR+D("{Best,|Thanks,|Talk soon,}")+D("%sender-firstname%")+BR+D("%sender-name%")+D("W&S Quality Cleaning Service")
GEO='{{#if informalAddress}}{{informalAddress}}{{else}}the New York area{{/if}}'
IND='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your space{{/if}}'
def body(greet,*paras,ps=None):
    h=D(greet)
    for p in paras: h+=BR+D(p)
    h+=SIG
    if ps: h+=BR+D(ps)
    return h

STEPS=[
 {"subj":"{commercial cleaning|your cleaning service|keeping your space clean|office cleaning}",
  "body":body(G1,
    f"who takes care of the commercial cleaning for {IND} right now - in-house, or an outside company?",
    f"We're W&S Quality Cleaning Service, a local commercial cleaning company keeping offices, clinics, and professional spaces around {GEO} clean - nightly janitorial, floors, restrooms, and common areas.",
    "Can I put together a quick estimate for your space?",
    ps="P.S. the walkthrough's on us - just send over a day that works and I'll stop by.")},
 {"subj":"",
  "body":body(G2,
    "wanted to follow up on my note. A lot of the offices we take on had been let go a bit, and the team didn't realize how much had built up until we got in there.",
    f"We can do it nightly, weekly, or monthly around {GEO} so it always looks sharp for staff and clients.",
    "Want me to send over a quick quote?")},
 {"subj":"{consistency matters|the little things|a quick walkthrough}",
  "body":body(G2,
    "the thing most of our clients care about is consistency - the same crew, the same standard, every visit, without having to follow up.",
    "Happy to walk your space and show you exactly what we'd cover. Worth a quick look?")},
 {"subj":"",
  "body":body(G2,
    "I know switching or adding a cleaning service is easy to put off. If it's simpler, I can just send a ballpark so you have it for whenever you're ready.",
    "What's the best email for that?")},
 {"subj":"",
  "body":body(G2,
    "like I mentioned, we're already keeping a handful of offices and clinics nearby spotless.",
    "I can share what we do for them and put together pricing for your space - no pressure either way.")},
 {"subj":"",
  "body":body(G2,
    "I'll leave it here so I'm not crowding your inbox. Whenever commercial cleaning comes up - nightly, weekly, or a one-time deep clean - just reply and I'll get you a quote. The walkthrough's on us.")},
]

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
def build():
    _,cur=curl("GET",f"/campaigns/{CID}/sequences"); cur=cur or []
    payload=[]
    for i,s in enumerate(STEPS):
        st=cur[i] if i<len(cur) else None
        v0=(st.get("sequence_variants") or [{}])[0] if st else {}
        var={"variant_label":"A","subject":s["subj"],"email_body":s["body"]}
        if v0.get("id"): var["id"]=v0["id"]
        step={"seq_number":i+1,"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",[1,2,3,4,5,7][i]) if st else [1,2,3,4,5,7][i]},"seq_variants":[var]}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var in ("informalIndustry","informalAddress"):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}","office").replace("{{informalAddress}}","Manhattan")
    t=t.replace("%sender-firstname%","Wica").replace("%sender-name%","Wica Victoriana da Silva")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    probs=[]
    for i,s in enumerate(STEPS):
        for fld in ("subj","body"):
            if nested(s[fld]) or "}}}" in s[fld] or "{{{" in s[fld]: probs.append(f"S{i+1} {fld} nested/triple")
        low=re.sub("<[^>]+>"," ",s["body"]).lower()
        for w in ("free","guarantee","discount"," save ","cheap"):
            if re.search(r"\b"+w.strip()+r"\b",low): probs.append(f"S{i+1} spam '{w.strip()}'")
    print("validation:", "PASS" if not probs else probs)
    for i,s in enumerate(STEPS):
        print("="*56,f"\nSTEP {i+1} subj: {render(s['subj']) or '(reply)'}")
        print(render(s["body"]))
    if "--deploy" in sys.argv and not probs:
        c,r=curl("POST",f"/campaigns/{CID}/sequences",{"sequences":build()})
        time.sleep(1.5)
        _,seq=curl("GET",f"/campaigns/{CID}/sequences"); seq=seq or []
        print(f"\ndeploy: {c} -> {len(seq)} steps {[len(s.get('sequence_variants') or []) for s in seq]}")
    else: print("\n(dry run)")
