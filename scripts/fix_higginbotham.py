#!/usr/bin/env python3
"""Higginbotham Insurance (David Curry) — COH2-173098 triage.
Root cause of the stall / no-results: the 4-step sequence is EMPTY (0 variants on every
step) — nothing sends, so the campaign is effectively dead. David's own approved copy is
in the ticket (his Jun 18 revision: 4 emails, Day 1/6/11/16). The empty steps already carry
the matching delays [1,5,5,5]. This rebuilds the sequence with his exact wording (light
spintax only, for deliverability) and fixes the schedule (Mon-Thu+Sun -> Mon-Fri).

Run:  python3 fix_higginbotham.py            # validate + preview
      python3 fix_higginbotham.py --deploy    # apply in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"; CID=3510292

GH='{{#if first_name}}Hi {{first_name}},{{else}}Hi there,{{/if}}'
SIG=("<div><br></div><div>Best,</div><div>David</div><div><br></div>"
     "<div>David Curry, CIC, CPIA</div><div>Vice President</div><div>Higginbotham Insurance</div>")
def D(*paras): return "".join(f"<div><br></div><div>{p}</div>" for p in paras)

# David's approved copy (light spintax only; wording preserved)
STEPS=[
 {"subj":"your contractor business",  # Email 1 — Day 1, new thread
  "body":GH+D(
    "I work with contractors in your area and {wanted to reach out|figured I'd reach out}.",
    "Most of my clients come to me after years of just absorbing renewal increases without anyone actually digging into why. We take a different approach.",
    "How much are you paying for coverage right now? {Good chance|There's a good chance} we can sharpen that number and make sure the coverage actually fits your operation.")+SIG},
 {"subj":"",  # Email 2 — Day 6, reply on same thread
  "body":GH+D(
    "Want me to take a look? I'd do a quick review of what you have, flag anything that looks off, and see what the market looks like for your renewal.",
    "Just need your current carrier and renewal date to get started.")+SIG},
 {"subj":'your contractor business{{#if informalAddress}} in the {{informalAddress}} area{{else}}{{/if}}',  # Email 3 — Day 11, new thread
  "body":GH+D(
    "When's your next renewal? It's the best window to actually shop your program properly, not just re-sign on the same terms.",
    "We've helped other contractors in your space lower premiums while cleaning up gaps in their coverage. The two usually go together when someone takes the time to look.",
    "Worth a quick comparison?")+SIG},
 {"subj":"",  # Email 4 — Day 16, reply on same thread
  "body":GH+D(
    "Happy to pull something together whenever the timing works. Takes a few minutes on my end.",
    "And if you've got coverage you're locked into right now, we can still make sure you're set up for a better outcome at the next renewal. That's most of what we do between renewals anyway.",
    "Just say the word.")+SIG},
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
def render(t):
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","John")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    _,cur=curl("GET",f"/campaigns/{CID}/sequences")
    probs=[f"S{i+1} nested/triple" for i,s in enumerate(STEPS) if nested(s['body']) or nested(s['subj']) or '}}}' in s['body']]
    print("validation:", "PASS" if not probs else probs)
    for i,s in enumerate(STEPS):
        print("="*60,f"\nEMAIL {i+1}  subj={render(s['subj']) or '(reply, no subject)'}")
        print(render(s['body']))
    if "--deploy" in sys.argv and not probs:
        payload=[]
        for i,s in enumerate(STEPS):
            st=cur[i] if i<len(cur) else None
            dd=(st.get("seq_delay_details") or {}) if st else {}
            step={"seq_number":i+1,"seq_delay_details":{"delay_in_days":dd.get("delayInDays") or [1,5,5,5][i]},
                  "seq_variants":[{"variant_label":"A","subject":s["subj"],"email_body":s["body"]}]}
            if st and st.get("id"): step["id"]=st["id"]
            payload.append(step)
        c,r=curl("POST",f"/campaigns/{CID}/sequences",{"sequences":payload}); print("\nseq deploy:",c)
        time.sleep(2)
        _,chk=curl("GET",f"/campaigns/{CID}/sequences")
        print("now:",[(s.get('seq_number'),len(s.get('sequence_variants') or []),(s.get('sequence_variants') or [{}])[0].get('subject')) for s in (chk or [])])
        # fix schedule Mon-Fri
        _,cc=curl("GET",f"/campaigns/{CID}")
        sc=(cc or {}).get("scheduler_cron_value") or {}
        sch={"timezone":sc.get("tz","America/New_York"),"days_of_the_week":[1,2,3,4,5],
             "start_hour":sc.get("startHour","08:00"),"end_hour":sc.get("endHour","18:00"),
             "min_time_btw_emails":(cc or {}).get("min_time_btwn_emails",40),"max_new_leads_per_day":300}
        cS,_=curl("POST",f"/campaigns/{CID}/schedule",sch); print("schedule Mon-Fri:",cS)
    else:
        print("\n(dry run)")
