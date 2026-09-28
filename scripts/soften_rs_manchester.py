#!/usr/bin/env python3
"""Rolling Suds - Manchester (Tim Richard) — COH2-173021.
Targeted edits (not a full regen) to both 12-step sequences (3601257 Commercial, 3601260 RE/PM/HOA):
  1. Shift CTAs from immediate site-visit asks -> softer "open to connecting this week".
  2. Remove last names from signatures (drop %sender-name%, keep %sender-firstname% + company).
Updates copy IN PLACE on existing step + variant ids.

Run:  python3 soften_rs_manchester.py            # validate + preview
      python3 soften_rs_manchester.py --deploy    # apply both + bump daily volume
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
CIDS=[3601257,3601260]

# site-visit CTA phrase -> softer connect ask (specific first)
REPL=[
 ("Can I swing by to take a look?","Are you open to connecting this week?"),
 ("Mind if I swing by to take a look?","Open to connecting this week?"),
 ("What's a good day for a quick site visit?","What's a good day to connect this week?"),
 ("What's a good day for a quick walk-through?","What's a good day to connect this week?"),
 ("Worth a quick call to set up a walk-through?","Worth a quick call this week?"),
 ("When's a good time for me to swing by and take a look?","When's a good time to connect this week?"),
 ("When's a good time for me to swing by for a quick walk-through?","When's a good time to connect this week?"),
 ("When's a good time for me to swing by?","When's a good time to connect this week?"),
 ("no charge for the walk-through","no obligation"),
 ("the walk-through's on us","no obligation either way"),
 ("set up a walk-through","connect this week"),
 ("for a quick walk-through","to connect this week"),
 ("for a quick site visit","to connect this week"),
 ("swing by and take a look","connect this week"),
 ("swing by to take a look","connect this week"),
 ("swing by","connect"),
 ("walk-through","chat"),
 ("walkthrough","chat"),
 ("site visit","call"),
]
def soften(t):
    for a,b in REPL: t=t.replace(a,b)
    # remove last-name line: drop %sender-name% div (+ any adjacent blank line)
    t=re.sub(r"(<div><br></div>|<br>)?<div>%sender-name%</div>","",t)
    return t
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
    _,cur=curl("GET",f"/campaigns/{cid}/sequences")
    payload=[]
    for st in cur:
        vs=[]
        for v in st.get("sequence_variants") or []:
            vs.append({"id":v["id"],"variant_label":v.get("variant_label"),"subject":soften(v.get("subject") or ""),"email_body":soften(v.get("email_body") or "")})
        payload.append({"id":st["id"],"seq_number":st["seq_number"],"seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",1)},"seq_variants":vs})
    return payload

if __name__=="__main__":
    probs=[]; sv_left=0
    for cid in CIDS:
        for st in build(cid):
            for v in st["seq_variants"]:
                blob=v["subject"]+" "+v["email_body"]
                if nested(v["email_body"]) or nested(v["subject"]): probs.append(f"{cid} S{st['seq_number']}{v['variant_label']} nested")
                if "%sender-name%" in blob: probs.append(f"{cid} S{st['seq_number']}{v['variant_label']} still has last name")
                sv_left+=len(re.findall(r"swing by|walk-?through|site visit",blob,re.I))
    print("validation:", "PASS" if not probs else probs[:8])
    print("site-visit phrases remaining:",sv_left)
    # preview
    p=build(3601257)
    b=p[0]["seq_variants"][0]["email_body"]
    print("--- SEQ1[A] tail after edit ---"); print(b[-260:])
    if "--deploy" in sys.argv and not probs and sv_left==0:
        for cid in CIDS:
            c,r=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid)}); print(f"deploy seq {cid}: {c}")
            # volume: re-post full schedule with a higher daily new-lead cap (preserve tz/days/hours)
            _,cc=curl("GET",f"/campaigns/{cid}")
            sc=(cc or {}).get("scheduler_cron_value") or {}
            days=sc.get("days") or [1,2,3,4,5]
            sch={"timezone":sc.get("tz","America/New_York"),"days_of_the_week":days,
                 "start_hour":sc.get("startHour","09:00"),"end_hour":sc.get("endHour","18:00"),
                 "min_time_btw_emails":(cc or {}).get("min_time_btwn_emails",40),"max_new_leads_per_day":500}
            c2,_=curl("POST",f"/campaigns/{cid}/schedule",sch); print(f"  volume max_new/day->500: {c2}")
            time.sleep(2)
    else:
        print("\n(dry run)")
