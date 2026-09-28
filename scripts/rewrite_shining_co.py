#!/usr/bin/env python3
"""Rewrite the 3 DRAFTED The Shining Co. campaigns (Alfonso Pugh, RedBird, Aurora CO)
with the top-performing cleaning template — COH2-172099.

Template: the flattened Cascade Home Cleaning sequence (1567334) — the best-performing
cleaning campaign by interested + reply rate (0.86% int / 3.0% reply), well above the
audience-specific commercial/construction winners. Its body adapts to any audience via
{{informalIndustry}}; per-audience subjects + P.S. tailor it to Direct Commercial (office
emphasis), PM/RE, and Construction. Nested spintax flattened; no rotating-title signature.

8-step opener/check-in sequence updated IN PLACE onto the campaigns' existing step IDs.

Run:  python3 rewrite_shining_co.py            # validate + preview
      python3 rewrite_shining_co.py <cid>      # deploy one campaign
      python3 rewrite_shining_co.py --all      # deploy all three
"""
import sys, json, subprocess, time, re

KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BRDIV="<div><br></div>"
CO="The Shining Co."

GREET=("{{#if emailType '==' \"personal\"}}{Hi {{first_name}},|Hello {{first_name}},|Hey {{first_name}},|{{first_name}},}"
       "{{else}}{Hi,|Hello,|Hey,}{{/if}}")
WHO=("{I own|We are} a {local|family-run|local and family-operated|family-operated local} {janitorial|cleaning} "
     "{biz|business|company} in {{#if informalAddress}}{the area|the area (like {{informalAddress}})}{{else}}the area{{/if}} "
     "that {{#if informalIndustry}}{cleans for others like your {{informalIndustry}}|partners with others like your "
     "{{informalIndustry}}|partners with others in the {{informalIndustry}} space for cleans}{{else}}{cleans for others "
     "like yourselves|cleans for others like yourself|partners with others like yourself|partners with others like "
     "yourselves}{{/if}}.")
CTA=("{Can I give an estimate if this could help?|Can we give an estimate?|Could this help?|Can I give more info?|"
     "Can we send more info?|Would this help?|Let me know and I can send more info!|Can I register as a vendor?|"
     "If possible, would love to register as a vendor!|Can send over a price list?}")
CHK1=("{Wanted to check-in|Just checking in|Thought I'd reach out|It's been a while}, {because|as} "
      "{{#if informalAddress}}{I was in the area again.|I'll be in the area again.|I was just in {{informalAddress}} and "
      "thought of you.|I was in {{informalAddress}} and remembered this.}{{else}}{I was in the area again.|I'll be in the "
      "area again.|I was just in town and thought of you.|I was in the area and remembered this.}{{/if}}")
CHK2=("{I own|We're} a {family-run|local} {janitorial|cleaning} {company|business} that {focuses exclusively|specializes|"
      "works primarily} in a similar {coverage area|service area|focus area} as you.")
CHK3=("The timing {might not be right|may not be ideal|might not be perfect} to {outsource cleaning services|start "
      "outsourcing cleaning|consider cleaning services}, so we'll be here in case it {could ever be of help|is ever "
      "needed|becomes relevant} in the future.")

def sig(): return (D("{Best|Thanks|Let me know}, &nbsp;")+D("%sender-firstname%")+BRDIV+D("%sender-name%")+D(CO))
def opener_body(ps): return D(GREET)+BRDIV+D(WHO)+BRDIV+D(CTA)+BRDIV+sig()+BRDIV+D(ps)
def checkin_body(): return D(GREET)+BRDIV+D(CHK1)+BRDIV+D(CHK2)+BRDIV+D(CHK3)+BRDIV+sig()

PMRE={"op":['Property Cleaning','Property Partnership','Properties re: cleaning','Partnership re: cleaning','Cleaning',
       'Cleaning?','Your properties','Saw your properties','Cleaning services?'],
 "ck":['{{#if informalAddress}}{{informalAddress}}{{else}}Your area{{/if}}',
       'Your {{#if informalIndustry}}{{informalIndustry}}{{else}}Properties{{/if}}',
       'Your {{#if informalIndustry}}{{informalIndustry}} focus area{{else}}Listings{{/if}}','Similar areas?'],
 "ps":"{PS|P.S.} {we're always looking to|would love to} develop a long-term {partnership|relationship} - know how important consistently {spotless cleaning|high quality cleaning} is for your {properties|listings}!"}
DC={"op":['Office Cleaning','Commercial Cleaning','Janitorial services?','Your office','Cleaning your building','Cleaning',
       'Cleaning?','Your {{#if informalIndustry}}{{informalIndustry}}{{else}}space{{/if}}','Cleaning services?'],
 "ck":['{{#if informalAddress}}{{informalAddress}}{{else}}Your area{{/if}}',
       'Your {{#if informalIndustry}}{{informalIndustry}}{{else}}office{{/if}}','Office cleaning','Similar areas?'],
 "ps":"{PS|P.S.} {we're always looking to|would love to} develop a long-term {partnership|relationship} - know how important a consistently {spotless|clean, presentable} {space|building} is!"}
CON={"op":['Post-construction cleaning','Construction cleanup','Final clean?','Your job site','Cleaning after the build',
       'Post-construction','Cleanup crew?','Your {{#if informalIndustry}}{{informalIndustry}}{{else}}site{{/if}}','Cleaning services?'],
 "ck":['{{#if informalAddress}}{{informalAddress}}{{else}}Your area{{/if}}',
       'Your {{#if informalIndustry}}{{informalIndustry}}{{else}}job sites{{/if}}','Post-construction cleaning','Similar areas?'],
 "ps":"{PS|P.S.} {we're always looking to|would love to} {partner with|work alongside} builders long-term - know how important a {spotless|move-in-ready} {final clean|handover} is on every {job|build}!"}

CAMP={
 3634189:{"name":"Direct Commercial","cfg":DC,"steps":[9598589,9598590,9598591,9598592,9598593,9598594,9598595,9598596]},
 3634190:{"name":"PM/RE Outreach","cfg":PMRE,"steps":[9598602,9598603,9598604,9598605,9598606,9598607,9598608,9598609]},
 3634191:{"name":"Construction","cfg":CON,"steps":[9598610,9598611,9598612,9598613,9598614,9598615,9598616,9598617]},
}
LABELS="ABCDEFGHI"
LAYOUT=[('O',1),('C',4),('O',8),('C',4),('O',2),('C',4),('O',2),('C',4)]  # 8 steps

def sequences(cid):
    cfg=CAMP[cid]["cfg"]; step_ids=CAMP[cid]["steps"]
    ob=opener_body(cfg["ps"]); cb=checkin_body()
    out=[]
    for i,((kind,delay),sid) in enumerate(zip(LAYOUT,step_ids),1):
        subs=cfg["op"] if kind=='O' else cfg["ck"]
        body=ob if kind=='O' else cb
        vs=[{"variant_label":LABELS[j],"subject":s,"email_body":body} for j,s in enumerate(subs)]
        out.append({"id":sid,"seq_number":i,"seq_delay_details":{"delay_in_days":delay},"seq_variants":vs})
    return out

def nested(s):
    depth=0;i=0
    while i<len(s):
        if s[i:i+2]=="{{":
            c=s.find("}}",i); i=(c+2) if c!=-1 else len(s); continue
        if s[i]=="{":
            depth+=1
            if depth>1:return True
            i+=1;continue
        if s[i]=="}":
            depth=max(0,depth-1);i+=1;continue
        i+=1
    return False
def check():
    p=[]
    for cid in CAMP:
        for st in sequences(cid):
            for v in st["seq_variants"]:
                for nm,x in (("subj",v["subject"]),("body",v["email_body"])):
                    if nested(x): p.append(f"{cid} S{st['seq_number']}{v['variant_label']} {nm}: NESTED")
                    if "{{{" in x or "}}}" in x: p.append(f"{cid} S{st['seq_number']}{v['variant_label']} {nm}: triple")
                    if x.count("{{")!=x.count("}}"): p.append(f"{cid} S{st['seq_number']}{v['variant_label']} {nm}: unbal")
                blob=(v["subject"]+" "+v["email_body"]).lower()
                for w in ("free","guarantee","discount"," save "):
                    if re.search(r"\b"+w.strip()+r"\b",blob): p.append(f"{cid} S{st['seq_number']}: spam '{w.strip()}'")
    return p

def render(t,ind="office building",addr="Aurora"):
    t=re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var,val in (("informalIndustry",ind),("informalAddress",addr)):
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=t.replace("{{first_name}}","John").replace("{{informalIndustry}}",ind).replace("{{informalAddress}}",addr)
    t=t.replace("%sender-firstname%","Alfonso").replace("%sender-name%","Alfonso Pugh")
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","").strip()

def curl(method,path,payload=None,tries=8):
    url=f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}"
    args=["curl","-s","--max-time","45","-X",method,url,"-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    d=5
    for _ in range(tries):
        try: out=subprocess.run(args,capture_output=True,text=True,timeout=55).stdout
        except subprocess.TimeoutExpired: time.sleep(3); continue
        b,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b.lower(): time.sleep(d); d=min(d*2,45); continue
        return c,b
    return "429",None

if __name__=="__main__":
    probs=check()
    print(f"validating 3 campaigns / 8 steps each ...")
    if probs: print("FAILED:"); [print("  -",x) for x in probs]; sys.exit(1)
    print("PASSED: flat spintax, balanced braces, spam-clean.\n")
    print("="*66,"\nPREVIEW Direct Commercial opener:\n"+render(opener_body(DC["ps"])))
    print("-"*40,"\nPREVIEW Construction opener:\n"+render(opener_body(CON["ps"]),ind="construction company"))
    print("="*66)
    targets=[]
    if "--all" in sys.argv: targets=list(CAMP)
    else:
        for a in sys.argv[1:]:
            if a.isdigit() and int(a) in CAMP: targets.append(int(a))
    for cid in targets:
        code,body=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":sequences(cid)})
        print(f"  deploy {cid} ({CAMP[cid]['name']}): {code}  {str(body)[:80]}")
        time.sleep(3)
    if not targets: print("\n(dry run -- pass <cid> or --all to deploy)")
