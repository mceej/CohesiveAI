#!/usr/bin/env python3
"""Rebuild W&S Quality Cleaning - Commercial (3732134) on the HIGHEST-reply cleaning template:
Here's Your Shine - Commercial (3620801, 7.28% reply, many variants). Winning formula = short
neighborly "I was in the area and noticed your place" opener + soft low-friction CTA + heavy
spintax + 4-step opener/check-in cadence on long 8-day delays. Tailored to commercial cleaning,
Wica's sender identity, W&S branding; drops the winner's AI-tells (biz / "focuses exclusively" /
"Hope this finds you well"). 4 steps, 3/2/3/2 variants. Reconciles in place.

Run:  python3 ws_hys_template.py            # validate + preview
      python3 ws_hys_template.py --deploy    # apply in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"; CID=3732134
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
GD='{{#if emailType \'==\' "personal"}}{Hi|Hey|Hello} {{first_name}}{{else}}{Hi|Hey|Hello} there{{/if}}'   # dash-continued
GC='{{#if emailType \'==\' "personal"}}{Hi|Hey|Hello} {{first_name}},{{else}}{Hi|Hey|Hello} there,{{/if}}'  # comma
SIG=BR+D("{Best|Thanks|Let me know},")+D("%sender-firstname%")+BR+D("%sender-name%")+D("W&S Quality Cleaning Service")
def b(*paras): return "".join((BR if i else "")+D(p) for i,p in enumerate(paras))+SIG
ADDR='{{#if informalAddress}}{{informalAddress}}{{else}}the New York area{{/if}}'
AREA='{{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}'
IND='{{#if informalIndustry}}your {{informalIndustry}}{{else}}your space{{/if}}'

STEPS=[
 # STEP 1 - opener (day 1) - 3 variants
 {"d":1,"variants":[
   ("Your location{{#if informalAddress}} in {{informalAddress}}{{else}}?{{/if}}",
    b(GD+" - I {was|had a crew|had a team} {in the area|passing by|nearby} and {noticed|saw|came across} {{#if informalIndustry}}your {{informalIndustry}} {space|location}{{else}}your {space|location|building}{{/if}}.",
      f"We're W&S Quality Cleaning Service, a {{local|family-run|local, family-run}} commercial cleaning company that {{cleans for offices and businesses|handles janitorial, office, and floor care}} around {ADDR}.",
      "{Can I send a quick estimate if that'd help?|Can I put together a quick estimate?|Could this help - want me to send an estimate?|Worth a quick quote?}")),
   ("Commercial cleaning",
    b(GC+f" who {{takes care of|handles}} the commercial cleaning for {IND} right now - in-house, or an outside company?",
      f"We're a {{local|family-run}} commercial cleaning company keeping offices, clinics, and professional spaces around {ADDR} clean - nightly janitorial, floors, restrooms, and common areas.",
      "{Can I put together a quick estimate for your space?|Worth a quick quote?}")),
   ("Cleaning services?",
    b(GC+f" I {{run|own}} a {{local|family-run}} commercial cleaning company that cleans for offices and businesses around {ADDR}.",
      f"If you're {{open to it|ever comparing}}, I'd be glad to {{put together a quick estimate|send over pricing}} for {IND}.",
      "{What's a good day to take a quick look?|Want me to send a number over?}"))]},
 # STEP 2 - check-in (day 8) - 2 variants
 {"d":8,"variants":[
   ("{{#if informalAddress}}{{informalAddress}}{{else}}Your {space|facility|area}{{/if}}",
    b(GC+" {just checking in|wanted to follow up|circling back} - {I'll be in the area again|we're working nearby this week}.",
      f"We're a local commercial cleaning company that works with {{offices and businesses|professional spaces}} around {AREA}.",
      "{Can I put together a quick estimate if that'd help?|Could this help - want a quick quote?|Worth a look?}")),
   ("Your {{#if informalIndustry}}{{informalIndustry}} space{{else}}{space|location}{{/if}}",
    b(GC+" following up on my note. Whether you've got a cleaner now or handle it in-house, it's usually worth a quick comparison.",
      f"We keep offices and professional spaces around {AREA} consistently clean, on a schedule that works for you.",
      "{Want me to send over a quick quote?|Can I put a number together?}"))]},
 # STEP 3 - opener B (day 8) - 3 variants
 {"d":8,"variants":[
   ("Keeping your space clean",
    b(GC+" the thing most of our clients care about is consistency - the same crew, the same standard, every visit, without having to follow up.",
      f"We keep offices, clinics, and professional spaces around {AREA} clean on a schedule that fits you.",
      "{Happy to walk your space and show you what we'd cover - worth a quick look?|Want me to put a quick number together?}")),
   ("Your building",
    b(GD+" - {I was|had a crew} {in the area|nearby} again and thought I'd reach back out.",
      f"We're a local commercial cleaning company that cleans for {{offices and businesses|professional spaces}} around {AREA}.",
      "{Can I send a quick estimate?|Could this help?}")),
   ("A quick number",
    b(GC+" I know adding or switching a cleaning service is easy to put off. If it's simpler, I can just send a ballpark so you have it for whenever you're ready.",
      "{What's the best email for that?|Want me to send it over?}"))]},
 # STEP 4 - check-in / close (day 8) - 2 variants
 {"d":8,"variants":[
   ("",
    b(GC+" like I mentioned, we're already keeping a handful of offices and clinics nearby spotless.",
      "I can share what we do for them and put together pricing for your space - no pressure either way.")),
   ("",
    b(GC+" I'll leave it here so I'm not crowding your inbox.",
      "Whenever commercial cleaning comes up - nightly, weekly, or a one-time deep clean - just reply and I'll get you a quick estimate. The walkthrough's on us."))]},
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
        b_,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b_.lower(): time.sleep(d);d=min(d*2,45);continue
        try: return c,json.loads(b_)
        except: return c,b_
    return "429",None
def build():
    _,cur=curl("GET",f"/campaigns/{CID}/sequences"); cur=cur or []
    payload=[]
    for i,s in enumerate(STEPS):
        st=cur[i] if i<len(cur) else None
        exist=(st.get("sequence_variants") or []) if st else []
        vs=[]
        for j,(subj,body) in enumerate(s["variants"]):
            vv={"variant_label":chr(65+j),"subject":subj,"email_body":body}
            if j<len(exist) and exist[j].get("id"): vv["id"]=exist[j]["id"]
            vs.append(vv)
        step={"seq_number":i+1,"seq_delay_details":{"delay_in_days":s["d"]},"seq_variants":vs}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var in ("informalIndustry","informalAddress"):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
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
        for subj,body in s["variants"]:
            if nested(body) or nested(subj) or "}}}" in body or "{{{" in body: probs.append(f"S{i+1} nested/triple")
            low=re.sub("<[^>]+>"," ",body).lower()
            for w in ("free","guarantee","discount"," save ","cheap"," biz "):
                if re.search(r"\b"+w.strip()+r"\b",low): probs.append(f"S{i+1} spam '{w.strip()}'")
    print("validation:", "PASS" if not probs else probs)
    print("template: Here's Your Shine (3620801, 7.28% reply) | new:",[len(s['variants']) for s in STEPS],"variants/step, delays",[s['d'] for s in STEPS])
    for i,s in enumerate(STEPS):
        print("="*56,f"\nSTEP {i+1} (day {s['d']}) — {len(s['variants'])} variants")
        subj,body=s["variants"][0]
        print(f"[A] subj: {render(subj) or '(reply)'}"); print(render(body))
    if "--deploy" in sys.argv and not probs:
        c,r=curl("POST",f"/campaigns/{CID}/sequences",{"sequences":build()})
        time.sleep(1.5)
        _,seq=curl("GET",f"/campaigns/{CID}/sequences"); seq=seq or []
        print(f"\ndeploy: {c} -> {len(seq)} steps, variants/step={[len(s.get('sequence_variants') or []) for s in seq]}")
    else: print("\n(dry run)")
