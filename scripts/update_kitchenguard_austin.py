#!/usr/bin/env python3
"""Kitchen Guard (Rey Miguel) - Restaurants (TX), campaign 2680363 — Linear COH2-172261.
Client request (via Rey / Dawn from Orlando): change the offer from an upfront QUOTE to a
COMPLIMENTARY INSPECTION ("come by and inspect the complete exhaust system, hood to roof,
for fire safety"). Keeps all the existing context (grease/fire-code/documentation) — only
the quote/price CTAs are swapped, via exact-string replacements so it applies cleanly to
the 4-step sequence and its two repeats (steps 5-8, 9-12).

Run:  python3 update_kitchenguard_austin.py            # apply to local json + validate
      python3 update_kitchenguard_austin.py --deploy   # push updates in place
"""
import sys, json, subprocess, time, re

KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE="https://server.smartlead.ai/api/v1"
CID=2680363

# (old exact substring, new substring) — quote/price offers -> complimentary inspection
SUBJECT_REPL = ("hood cleaning quote", "complimentary inspection")
REPLACEMENTS = [
 ("Would it make sense to get a quote together for your kitchen - want me to send one over based on your setup?",
  "Would it help if I came by for a complimentary inspection of your hood and exhaust system - hood to roof - to make sure everything's up to fire code?"),
 ("Either setup, I'm happy to put together a price for your kitchen - want me to send that over, or is there a better person to connect with about this?",
  "Either setup, I'm happy to swing by for a complimentary inspection of your exhaust system - or is there a better person to connect with about this?"),
 ("Who's the right person there to get a cleaning quote in front of?",
  "Who's the right person there to set up a complimentary inspection with?"),
 ("Free {this week|Thursday|Friday} for a quick walkthrough so I can put a price together?",
  "Any chance {this week|Thursday|Friday} works for a quick complimentary inspection of your hood and exhaust system?"),
 ("Happy to send a quote based on your kitchen size and cooking volume - want me to put that together?",
  "Happy to come by for a complimentary inspection and check the whole system for a kitchen your size - want me to swing by?"),
 ("Do you have a vendor locked in for hood cleaning, or are you open to getting a competitive price?",
  "Do you have a vendor locked in for hood cleaning, or are you open to a complimentary inspection?"),
 ("If you're on a contract that's coming up or just want to see what else is out there, want me to send over a breakdown of what we {handle|cover|do} and what pricing looks like for a kitchen your size?",
  "If you're on a contract that's coming up or just want to see where things stand, want me to come by for a complimentary inspection of what we'd {handle|cover|check} for a kitchen your size?"),
 ("Hood cleaning for your kitchen - want a price?",
  "Hood cleaning for your kitchen - want a complimentary inspection?"),
 ("If there's a gap, I can put a quote together fast - want me to send one over?",
  "If there's a gap, I can swing by for a quick complimentary inspection - want me to set that up?"),
 ("Would it help to get a quote in front of whoever handles this for your kitchen?",
  "Would it help to set up a complimentary inspection for whoever handles this at your kitchen?"),
 ("Want me to send over what that looks like for a kitchen your size and what the price would be?",
  "Want me to come by for a complimentary inspection and walk you through what that looks like for a kitchen your size?"),
 ("Just want to make sure the right person sees a quote for hood and exhaust cleaning before you need it in a hurry.",
  "Just want to make sure the right person can get a complimentary inspection scheduled for hood and exhaust cleaning before you need it in a hurry."),
 ("Want me to put a price together for your setup - what's the best way to get that to you?",
  "Want me to come by for a complimentary inspection of your setup - what's the best way to get that scheduled?"),
 ("If you want to get ahead of it before the next visit, want me to send over a quote this week?",
  "If you want to get ahead of it before the next visit, want me to come by for a complimentary inspection this week?"),
 ("Want me to put a quote together so you have something to compare against what you're paying now?",
  "Want me to come by for a complimentary inspection so you have something to compare against what you're paying now?"),
 ("We assess cooking type and volume when we quote, so you get a cleaning frequency that actually matches your kitchen's output rather than a one-size schedule.",
  "We assess cooking type and volume during the inspection, so you get a cleaning frequency that actually matches your kitchen's output rather than a one-size schedule."),
 ("Want me to send a quote built around your specific setup?",
  "Want me to come by for a complimentary inspection built around your specific setup?"),
 ("Would it be useful to have that kind of coverage in place - want me to send pricing?",
  "Would it be useful to have that kind of coverage in place - want me to come by for a complimentary inspection?"),
 ("Got a quote ready for your kitchen - want me to send it over?",
  "Happy to come by for a complimentary inspection of your kitchen - want me to set it up?"),
 ("If anything changes - new vendor, inspection coming up, or just want a price to compare - reply here and I'll get you a quote same day.",
  "If anything changes - new vendor, inspection coming up, or you just want a second set of eyes - reply here and I'll set up a complimentary inspection."),
 ("Want me to send a quote you can file away for when the time is right?",
  "Want me to come by for a complimentary inspection so you have it on file for when the time is right?"),
 ("If it's the latter, that's exactly where we {help|come in|step in} - and a quote takes about two minutes to put together.",
  "If it's the latter, that's exactly where we {help|come in|step in} - and a complimentary inspection takes about ten minutes."),
 ("Still want that hood cleaning quote?",
  "Still want that complimentary hood inspection?"),
 ("If the timing ever shifts or you want a second opinion on what you're paying, feel free to reply and I'll put something together.",
  "If the timing ever shifts or you'd like a second opinion on your current setup, just reply and I'll come by for a complimentary inspection."),
]

def transform(text):
    n=0
    # subject option
    if SUBJECT_REPL[0] in text:
        text=text.replace(SUBJECT_REPL[0],SUBJECT_REPL[1]); n+=1
    for old,new in REPLACEMENTS:
        if old in text:
            c=text.count(old); text=text.replace(old,new); n+=c
    return text,n

def req(method,path,payload=None,tries=8):
    url=f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}"
    args=["curl","-s","-X",method,url,"-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    d=5
    for _ in range(tries):
        out=subprocess.run(args,capture_output=True,text=True,timeout=120).stdout
        b,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b.lower(): time.sleep(d); d=min(d*2,45); continue
        try: return c,json.loads(b)
        except: return c,b
    return "429",None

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

if __name__=="__main__":
    d=json.load(open("/tmp/kg.json"))
    total_repl=0; new_steps=[]; residual=[]; problems=[]
    for s in d:
        step={"id":s["id"],"seq_number":s["seq_number"],
              "seq_delay_details":{"delay_in_days":s["seq_delay_details"].get("delayInDays")}}
        vs=s.get("sequence_variants") or []
        if vs:
            nv=[]
            for v in vs:
                subj,sn=transform(v.get("subject") or "")
                body,bn=transform(v.get("email_body") or "")
                total_repl+=sn+bn
                for w in ("quote","pricing"," price","estimate"):
                    if w in body.lower(): residual.append(f"S{s['seq_number']}{v['variant_label']}: '{w.strip()}'")
                if nested(body) or nested(subj): problems.append(f"S{s['seq_number']}{v['variant_label']}: nested")
                if body.count("{{")!=body.count("}}"): problems.append(f"S{s['seq_number']}{v['variant_label']}: unbalanced")
                if re.search(r"\bfree\b",body.lower()): problems.append(f"S{s['seq_number']}{v['variant_label']}: 'free'")
                nv.append({"id":v["id"],"variant_label":v["variant_label"],"subject":subj,"email_body":body})
            step["seq_variants"]=nv
        new_steps.append(step)

    print(f"total CTA replacements applied: {total_repl}")
    print("residual quote/price/estimate:", residual if residual else "NONE")
    print("structural problems:", problems if problems else "NONE")
    if residual or problems:
        print("\nABORT: clean up before deploy."); sys.exit(1)

    # preview one rewritten opener + one bump + one breakup
    def render(t):
        t=re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
        t=t.replace("{{first_name}}","John").replace("{{city}}","Austin").replace("{{sl_time_of_day}}","afternoon").replace("%sender-firstname%","Rey")
        while True:
            m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
            if not m:break
            t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
        return t.replace("<br>","\n")
    print("\n"+"="*66)
    print("PREVIEW S1A:\n"+render(new_steps[0]["seq_variants"][0]["email_body"]))
    print("-"*40)
    print("PREVIEW S3E (was 'Got a quote ready...'):\n"+render(new_steps[2]["seq_variants"][4]["email_body"]))
    print("="*66)

    if "--deploy" in sys.argv:
        code,resp=req("POST",f"/campaigns/{CID}/sequences",{"sequences":new_steps})
        print(f"\ndeploy: {code}  {str(resp)[:120]}")
    else:
        print("\n(dry run -- pass --deploy to push)")
