#!/usr/bin/env python3
"""Create RE/PM campaigns for two RedBird-whitelabel commercial-cleaning customers:
  - Colorado Building Maintenance (Frank Martin, Aurora CO)  — COH2-171609
  - Prasads Cleaning (Nigel Prasad, Sacramento CA)           — COH2-171611

Template: the top-performing cleaning RE/PM campaign by interested + reply rate —
Cascade Home Cleaning (1567334): 0.86% interested, 3.0% reply over 5.7k sends.
Mirrors its proven opener/check-in alternating structure and copy (which already
fits commercial cleaning: "{janitorial|cleaning}", vendor registration, properties/
listings, long-term-partnership PS). Two fixes vs the source:
  - Flattened the nested spintax in the CTA (Smartlead leaks a literal "{" otherwise).
  - Dropped the rotating-title signature ({Owner,|CEO,|Manager,|Founder,|Managing
    Partner,}) used by the customers' Commercial campaigns — signs %sender-name% +
    company only (inbox-driven, matches their setup, no false titles).

Run:  python3 build_redbird_cleaning_repm.py            # validate + preview
      python3 build_redbird_cleaning_repm.py --deploy   # create both (DRAFTED)
"""
import sys, json, subprocess, time, re

KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"
BASE="https://server.smartlead.ai/api/v1"

def D(s): return "<div>"+s+"</div>"
BRDIV="<div><br></div>"

GREET=("{{#if emailType '==' \"personal\"}}{Hi {{first_name}},|Hello {{first_name}},|Hey {{first_name}},|{{first_name}},}"
       "{{else}}{Hi,|Hello,|Hey,}{{/if}}")
WHO=("{I own|We are} a {local|family-run|local and family-operated|family-operated local} {janitorial|cleaning} "
     "{biz|business|company} in {{#if informalAddress}}{the area|the area (like {{informalAddress}})}{{else}}the area{{/if}} "
     "that {{#if informalIndustry}}{cleans for others like your {{informalIndustry}}|partners with others like your "
     "{{informalIndustry}}|partners with others in the {{informalIndustry}} space for cleans}{{else}}{cleans for others "
     "like yourselves|cleans for others like yourself|partners with others like yourself|partners with others like "
     "yourselves}{{/if}}.")
# CTA flattened (source nested {I|we} and {could|would} inside the outer block)
CTA=("{Can I give an estimate if this could help?|Can we give an estimate?|Could this help?|Can I give more info?|"
     "Can we send more info?|Would this help?|Let me know and I can send more info!|Can I register as a vendor?|"
     "If possible, would love to register as a vendor!|Can send over a price list?}")
PS=("{PS|P.S.} {we're always looking to|would love to} develop a long-term {partnership|relationship} - know how "
    "important consistently {spotless cleaning|high quality cleaning} is for your {properties|listings}!")
CHK1=("{Wanted to check-in|Just checking in|Thought I'd reach out|It's been a while}, {because|as} "
      "{{#if informalAddress}}{I was in the area again.|I'll be in the area again.|I was just in {{informalAddress}} and "
      "thought of you.|I was in {{informalAddress}} and remembered this.}{{else}}{I was in the area again.|I'll be in the "
      "area again.|I was just in town and thought of you.|I was in the area and remembered this.}{{/if}}")
CHK2=("{I own|We're} a {family-run|local} {janitorial|cleaning} {company|business} that {focuses exclusively|specializes|"
      "works primarily} in a similar {coverage area|service area|focus area} as you.")
CHK3=("The timing {might not be right|may not be ideal|might not be perfect} to {outsource cleaning services|start "
      "outsourcing cleaning|consider cleaning services}, so we'll be here in case it {could ever be of help|is ever "
      "needed|becomes relevant} in the future.")

OPENER_SUBJECTS=['Property Cleaning','Property Partnership','Properties re: cleaning','Partnership re: cleaning',
                 'Cleaning','Cleaning?','Your properties','Saw your properties','Cleaning services?']
CHECKIN_SUBJECTS=['{{#if informalAddress}}{{informalAddress}}{{else}}Your area{{/if}}',
                  'Your {{#if informalIndustry}}{{informalIndustry}}{{else}}Properties{{/if}}',
                  'Your {{#if informalIndustry}}{{informalIndustry}} focus area{{else}}Listings{{/if}}',
                  'Similar areas?']
# (kind, delay) — mirrors Cascade's opener/check-in alternation (steps 1-10)
LAYOUT=[('O',1),('C',4),('O',8),('C',4),('O',2),('C',4),('O',2),('C',4),('O',2),('C',4)]

def sig(company):
    return (D("{Best|Thanks|Let me know}, &nbsp;")+D("%sender-firstname%")+BRDIV+D("%sender-name%")+D(company))
def opener_body(company):
    return D(GREET)+BRDIV+D(WHO)+BRDIV+D(CTA)+BRDIV+sig(company)+BRDIV+D(PS)
def checkin_body(company):
    return D(GREET)+BRDIV+D(CHK1)+BRDIV+D(CHK2)+BRDIV+D(CHK3)+BRDIV+sig(company)

def sequences(company):
    steps=[]
    for i,(kind,delay) in enumerate(LAYOUT,1):
        if kind=='O':
            body=opener_body(company); subs=OPENER_SUBJECTS
        else:
            body=checkin_body(company); subs=CHECKIN_SUBJECTS
        vars_=[{"variant_label":chr(65+j),"subject":s,"email_body":body} for j,s in enumerate(subs)]
        steps.append({"seq_number":i,"seq_delay_details":{"delay_in_days":delay},"seq_variants":vars_})
    return steps

CUSTOMERS=[
 {"name":"Colorado Building Maintenance - RE/PM","company":"Colorado Building Maintenance","tz":"America/Denver"},
 {"name":"Prasads Cleaning - RE/PM","company":"Prasads Cleaning","tz":"America/Los_Angeles"},
]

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
def check(company):
    p=[]
    for step in sequences(company):
        for v in step["seq_variants"]:
            for nm,x in (("subject",v["subject"]),("body",v["email_body"])):
                if nested(x): p.append(f"S{step['seq_number']}{v['variant_label']} {nm}: NESTED")
                if "{{{" in x or "}}}" in x: p.append(f"S{step['seq_number']}{v['variant_label']} {nm}: triple-brace")
                if x.count("{{")!=x.count("}}"): p.append(f"S{step['seq_number']}{v['variant_label']} {nm}: unbalanced")
            blob=(v["subject"]+" "+v["email_body"]).lower()
            for w in SPAM:
                if w in ("%","$"):
                    if w in blob.replace("%sender-firstname%","").replace("%sender-name%",""): p.append(f"S{step['seq_number']}: stray {w}")
                    continue
                if re.search(r"\b"+re.escape(w)+r"\b",blob): p.append(f"S{step['seq_number']}: spam '{w}'")
    return p

def render(t,ind="property management company",addr="Aurora"):
    t=re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var,val in (("informalIndustry",ind),("informalAddress",addr)):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=t.replace("{{first_name}}","John").replace("{{informalIndustry}}",ind).replace("{{informalAddress}}",addr)
    t=t.replace("%sender-firstname%","Frank").replace("%sender-name%","Frank Martin")
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","").strip()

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

def deploy(cust):
    code,b=curl("POST","/campaigns/create",{"name":cust["name"],"client_id":None})
    cid=json.loads(b)["id"]; time.sleep(3)
    s1,_=curl("POST",f"/campaigns/{cid}/schedule",{"timezone":cust["tz"],"days_of_the_week":[1,2,3,4,5],
        "start_hour":"09:00","end_hour":"17:00","min_time_btw_emails":40,"max_new_leads_per_day":300}); time.sleep(3)
    s2,_=curl("POST",f"/campaigns/{cid}/settings",{"track_settings":["DONT_TRACK_EMAIL_OPEN","DONT_TRACK_LINK_CLICK"],
        "stop_lead_settings":"REPLY_TO_AN_EMAIL","send_as_plain_text":True,"follow_up_percentage":40,"unsubscribe_text":""}); time.sleep(3)
    sc,_=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":sequences(cust["company"])}); time.sleep(2)
    print(f"  cid={cid}  schedule={s1} settings={s2} sequences={sc}  {cust['name']}")
    return cid

if __name__=="__main__":
    allp=[]
    for c in CUSTOMERS: allp+= [f"[{c['company']}] "+x for x in check(c["company"])]
    nvar=sum(len(s["seq_variants"]) for s in sequences("X"))
    print(f"validating {len(CUSTOMERS)} campaigns — {len(LAYOUT)} steps / {nvar} variants each ...")
    if allp: print("FAILED:"); [print("  -",x) for x in allp]; sys.exit(1)
    print("PASSED: flat spintax, balanced braces, spam-clean.\n")
    print("="*66,"\nPREVIEW opener (Colorado Building Maintenance):\n"+render(opener_body("Colorado Building Maintenance")))
    print("-"*40,"\nPREVIEW check-in:\n"+render(checkin_body("Colorado Building Maintenance")))
    print("="*66)
    if "--deploy" in sys.argv:
        ids={}
        for c in CUSTOMERS: ids[c["name"]]=deploy(c)
        json.dump(ids,open("/tmp/redbird_repm_ids.json","w"))
        print("\nIDS:",json.dumps(ids,indent=2))
    else:
        print("\n(dry run -- pass --deploy to create)")
