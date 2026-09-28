#!/usr/bin/env python3
"""Create "Divas Run (Edan Gelt) - RE/PM" campaign — Linear COH2-172310.
Modern Edge whitelabel. Divas Run = women's 5K / Half Marathon series (Chicago),
pitching local businesses on event partnerships / brand-in-hand / on-site presence.

Mirrors the approved sibling campaign 3620585 "Divas Run (Edan Gelt) - Local Business
Sponsorship" (same 4-step structure: opener + 3 same-thread follow-ups, same voice,
signature, and phone). Reframed for the RE/PM audience (real estate agencies +
property management): the value is local brand visibility in front of active,
mostly-women residents - many of them homeowners and renters in-market - rather than
product sampling.

Run:  python3 build_divas_run_repm.py            # validate + preview
      python3 build_divas_run_repm.py --deploy   # create (DRAFTED)
"""
import sys, json, subprocess, time, re

KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE="https://server.smartlead.ai/api/v1"
NAME="Divas Run (Edan Gelt) - RE/PM"

def D(s): return "<div>"+s+"</div>"
BR="<br>"
GREET="{{#if emailType '==' \"personal\"}}{Hi|Hello|Hey} {{first_name}},{{else}}{Hi|Hello|Hey} there,{{/if}}"
SIG=(D("{Best|Thanks},")+D("%sender-firstname%")+BR+D("%sender-name%")+D("Divas Run")
     +D("{224-545-9454|(224) 545-9454|224.545.9454}"))

def body(paras): return BR.join(D(p) for p in ([GREET]+paras)) + BR + SIG

STEPS=[
 {"delay":1,"subject":"{a local partnership idea|get in front of local homeowners|community brand visibility}",
  "paras":[
    "I head up partnerships for Divas Run, the 5K and Half Marathon series {{#if informalAddress}}in {{informalAddress}}{{else}}here in Chicago{{/if}}, and I came across {{#if informalIndustry}}your {{informalIndustry}}{{else}}your office{{/if}} while lining up local partners for our next event.",
    "Our events put your name in front of an engaged, mostly-women crowd of local residents - a lot of them homeowners and renters right in your market. Think on-site presence, brand-in-hand activations, and real face time with the kind of people you want to know your name.",
    "Worth a quick look at the partnership options? Happy to send the details."]},
 {"delay":4,"subject":"",
  "paras":[
    "Following up on my note. A lot of local agents and property managers use our events to get their name in front of new people in the neighborhood, and to be part of something that celebrates women and fitness in the community.",
    "There are a few ways to take part, from a simple on-site presence to a full activation. Want me to send the overview?"]},
 {"delay":5,"subject":"",
  "paras":[
    "One thing that makes our events work for real estate and property partners: the crowd is local, active, and paying attention. People leave remembering who showed up for their community, not just a logo on a banner.",
    "Glad to walk through the options and dates whenever it helps."]},
 {"delay":6,"subject":"",
  "paras":[
    "I will leave it here so I am not crowding your inbox.",
    "If getting your name in front of our runners - and the local homeowners and renters among them - is ever a fit, just reply and I will send the partnership options and dates."]},
]

def sequences():
    out=[]
    for i,st in enumerate(STEPS,1):
        out.append({"seq_number":i,"seq_delay_details":{"delay_in_days":st["delay"]},
                    "seq_variants":[{"variant_label":"A","subject":st["subject"],"email_body":body(st["paras"])}]})
    return out

def nested(s):
    depth=0;i=0
    while i<len(s):
        if s[i:i+2]=="{{":
            c=s.find("}}",i)
            if c==-1:break
            i=c+2;continue
        if s[i]=="{":
            depth+=1
            if depth>1:return True
            i+=1;continue
        if s[i]=="}":
            depth=max(0,depth-1);i+=1;continue
        i+=1
    return False
SPAM={"free","save","guarantee","guaranteed","risk-free","act now","limited time","click here","cheap","discount","100%","%","$"}
def check():
    p=[]
    for s in sequences():
        for v in s["seq_variants"]:
            for nm,x in (("subject",v["subject"]),("body",v["email_body"])):
                if nested(x): p.append(f"S{s['seq_number']} {nm}: nested")
                if "{{{" in x or "}}}" in x: p.append(f"S{s['seq_number']} {nm}: triple-brace")
                if x.count("{{")!=x.count("}}"): p.append(f"S{s['seq_number']} {nm}: unbalanced")
            blob=(v["subject"]+" "+v["email_body"]).lower()
            for w in SPAM:
                if w in ("%","$"):
                    if w in blob.replace("%sender-firstname%","").replace("%sender-name%",""): p.append(f"S{s['seq_number']}: stray {w}")
                    continue
                if re.search(r"\b"+re.escape(w)+r"\b",blob): p.append(f"S{s['seq_number']}: spam '{w}'")
    return p

def render(t,ind="real estate agency",addr="Chicago"):
    t=re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var,val in (("informalIndustry",ind),("informalAddress",addr)):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=t.replace("{{first_name}}","John").replace("{{informalIndustry}}",ind).replace("{{informalAddress}}",addr)
    t=t.replace("%sender-firstname%","Edan").replace("%sender-name%","Edan Gelt")
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

def curl(method,path,payload=None,tries=8):
    url=f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}"
    args=["curl","-s","--max-time","40","-X",method,url,"-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    d=5
    for _ in range(tries):
        try: out=subprocess.run(args,capture_output=True,text=True,timeout=50).stdout
        except subprocess.TimeoutExpired: time.sleep(3); continue
        b,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b.lower(): time.sleep(d); d=min(d*2,45); continue
        return c,b
    return "429",None

if __name__=="__main__":
    probs=check()
    print(f"validating '{NAME}' — {len(STEPS)} steps ...")
    if probs: print("FAILED:"); [print("  -",x) for x in probs]; sys.exit(1)
    print("PASSED: flat spintax, balanced braces, spam-clean.\n")
    print("="*66,"\nPREVIEW Seq1 (opener):\n"+render(body(STEPS[0]["paras"])))
    print("-"*40,"\nPREVIEW Seq2 (same-thread follow-up):\n"+render(body(STEPS[1]["paras"])))
    print("="*66)
    if "--deploy" in sys.argv:
        code,b=curl("POST","/campaigns/create",{"name":NAME,"client_id":None})
        cid=json.loads(b)["id"]; time.sleep(3)
        s1,_=curl("POST",f"/campaigns/{cid}/schedule",{"timezone":"America/Chicago","days_of_the_week":[1,2,3,4,5],
            "start_hour":"09:00","end_hour":"17:00","min_time_btw_emails":40,"max_new_leads_per_day":300}); time.sleep(3)
        s2,_=curl("POST",f"/campaigns/{cid}/settings",{"track_settings":["DONT_TRACK_EMAIL_OPEN","DONT_TRACK_LINK_CLICK"],
            "stop_lead_settings":"REPLY_TO_AN_EMAIL","send_as_plain_text":True,"follow_up_percentage":40,"unsubscribe_text":""}); time.sleep(3)
        sc,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":sequences()})
        print(f"\ncreated cid={cid}  schedule={s1}  settings={s2}  sequences={sc}  {NAME}")
    else:
        print("\n(dry run -- pass --deploy to create)")
