#!/usr/bin/env python3
"""Regenerate the sequences for the 3 Cactus Ridge campaigns (Phoenix AZ) - COH2-172177.
Rewrites copy IN PLACE (existing step + variant ids) from the top-performing cleaning
template (Cascade Home Cleaning 1567334), tailored per audience:
  3680889 Direct Commercial      -> commercial cleaning (offices/schools/churches/clinics)
  3680890 Move-In/Out (PM/RE)    -> turnover / make-ready cleans for property managers
  3680891 Post-Construction (GC) -> final post-construction cleans for builders/GCs
Company name drops "Home" for the commercial lines per the ticket ("Cactus Ridge Services");
kept as "Cactus Ridge Home Services" for the residential-turn Move-In/Out line.
Flat spintax only (no nesting); %sender-firstname%/%sender-name% sign-off.

Run:  python3 regen_cactus_ridge.py            # validate + preview
      python3 regen_cactus_ridge.py --deploy    # update all 3 in place
"""
import sys, json, subprocess, time, re

KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"
def D(s): return "<div>"+s+"</div>"
BR="<div><br></div>"
GREET=("{{#if emailType '==' \"personal\"}}{Hi {{first_name}},|Hey {{first_name}},|Hello {{first_name}},}"
       "{{else}}{Hi there,|Hey there,|Hello,}{{/if}}")

def sig(co):
    return D("{Best,|Thanks,|Talk soon,} &nbsp;")+D("%sender-firstname%")+BR+D("%sender-name%")+D(co)

# ---- audience configs: each has opener body, check-in body, subjects, and company ----
def dc(co):
    who=("{I run|I own} a {local|family-run|local, family-run} commercial cleaning {company|crew|business} "
         "{here in|around} {{#if informalAddress}}{{informalAddress}}{{else}}the Phoenix area{{/if}} that keeps "
         "{{#if informalIndustry}}{places like your {{informalIndustry}}|offices like yours}{{else}}offices, "
         "clinics, and commercial spaces{{/if}} clean - nightly janitorial, floors, restrooms, and common areas.")
    cta=("{Can I put together a quick estimate?|Want me to send over pricing?|Worth a quick quote?|"
         "Happy to send some numbers - want me to?|Can I get you a walkthrough and a price?}")
    ps=("{P.S.|PS} we're built for {a set schedule|recurring service}, so it {stays consistent|just gets handled} "
        "and you're not thinking about it.")
    op=D(GREET)+BR+D(who)+BR+D(cta)+BR+sig(co)+BR+D(ps)
    c1=("{Wanted to follow up|Just circling back|Thought I'd check in}, {a lot of|most} the {offices|buildings} we "
        "take on {were overdue|had been let go} and didn't realize how much had built up.")
    c2=("We can do it {one-time or on a schedule|nightly, weekly, or monthly} {around|across} "
        "{{#if informalAddress}}{{informalAddress}}{{else}}the Phoenix area{{/if}} so it always looks sharp.")
    ck=D(GREET)+BR+D(c1)+BR+D(c2)+BR+D("{Want me to send a quick estimate?|Happy to put a number together - want me to?}")+BR+sig(co)
    return {"co":co,"op":op,"ck":ck,
      "ops":["Cleaning your building","Commercial cleaning","Office cleaning","Janitorial services?","Your space",
             "Keeping it clean","Quick one","Cleaning services?"],
      "cks":["Following up","Circling back","Your building","Cleaning - checking in","Quick follow-up","Still open?"]}

def mio(co):
    who=("{I run|I own} a {local|family-run|local, family-run} cleaning {company|business} "
         "{around|here in} {{#if informalAddress}}{{informalAddress}}{{else}}the Phoenix area{{/if}} that handles "
         "move-in / move-out cleans for {property managers and owners|management companies|property teams} - "
         "make-readies between tenants so units show well and turn fast.")
    cta=("{Can I put together turnover pricing for you?|Want me to send a make-ready price list?|"
         "Worth a quick quote for your turns?|Happy to send numbers on move-out cleans - want me to?}")
    ps=("{P.S.|PS} we're set up for {quick-turn make-readies|fast turnovers}, so a unit can be {ready to show|"
        "rent-ready} the same week it's vacated.")
    op=D(GREET)+BR+D(who)+BR+D(cta)+BR+sig(co)+BR+D(ps)
    c1=("{Wanted to follow up|Just circling back|Thought I'd check in} on the turnover cleaning for the "
        "{units|properties} you manage {around|in} {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.")
    c2=("We handle the full make-ready - {kitchens, baths, floors, and windows|deep clean top to bottom} - on your "
        "schedule, so there's no gap between move-out and the next showing.")
    ck=D(GREET)+BR+D(c1)+BR+D(c2)+BR+D("{Worth comparing to your current setup?|Want me to send turnover pricing?}")+BR+sig(co)
    return {"co":co,"op":op,"ck":ck,
      "ops":["Turnover cleaning","Move-in / move-out cleans","Make-readies","Unit turnovers","Cleaning between tenants",
             "Your turns","Rent-ready cleans","Quick one"],
      "cks":["Following up on turnovers","Circling back","Your make-readies","Turnover cleaning","Quick follow-up","Still worth a look?"]}

def con(co):
    who=("{I run|I own} a {local|family-run|local, family-run} cleaning {company|crew|business} "
         "{around|here in} {{#if informalAddress}}{{informalAddress}}{{else}}the Phoenix area{{/if}} that handles "
         "post-construction cleans for {builders and GCs|general contractors|contractors and remodelers} - "
         "rough, final, and touch-up so the space is move-in ready for handover.")
    cta=("{Can I put together a quote for your next job?|Want me to send pricing for final cleans?|"
         "Worth a quick quote?|Happy to send numbers - want me to?}")
    ps=("{P.S.|PS} we can {match your build schedule|work around your punch list}, so the final clean never holds "
        "up your {handover|closeout}.")
    op=D(GREET)+BR+D(who)+BR+D(cta)+BR+sig(co)+BR+D(ps)
    c1=("{Wanted to follow up|Just circling back|Thought I'd check in}, we do the final clean on a lot of "
        "{builds and remodels|projects} {around|in} {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.")
    c2=("Dust-down, windows, floors, and fixtures - {handled to your timeline|ready for walkthrough} so it hands "
        "over clean.")
    ck=D(GREET)+BR+D(c1)+BR+D(c2)+BR+D("{Want me to quote your next one?|Happy to send pricing - want me to?}")+BR+sig(co)
    return {"co":co,"op":op,"ck":ck,
      "ops":["Post-construction cleaning","Final clean?","Your job site","Cleanup crew?","After the build",
             "Final cleans","Punch-list clean","Quick one"],
      "cks":["Following up","Circling back","Your job site","Final clean - checking in","Quick follow-up","Next build?"]}

CAMP={
 3680889:{"cfg":dc("Cactus Ridge Services"),      "name":"Direct Commercial"},
 3680890:{"cfg":mio("Cactus Ridge Home Services"),"name":"Move-In/Out (PM/RE)"},
 3680891:{"cfg":con("Cactus Ridge Services"),     "name":"Post-Construction (GCs)"},
}
LABELS="ABCDEFGHIJ"

def curl(method,path,payload=None,tries=8):
    args=["curl","-s","--max-time","45","-X",method,f"{BASE}{path}{'&' if '?' in path else '?'}api_key={KEY}","-w","\n%{http_code}"]
    if payload is not None: args+=["-H","Content-Type: application/json","-d",json.dumps(payload)]
    d=5
    for _ in range(tries):
        try: out=subprocess.run(args,capture_output=True,text=True,timeout=55).stdout
        except subprocess.TimeoutExpired: time.sleep(3); continue
        b,_,c=out.rpartition("\n")
        if c=="429" or "rate limit" in b.lower(): time.sleep(d); d=min(d*2,45); continue
        try: return c,json.loads(b)
        except: return c,b
    return "429",None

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

def build_payload(cid):
    cfg=CAMP[cid]["cfg"]
    code,seqs=curl("GET",f"/campaigns/{cid}/sequences")
    payload=[]; ocur=0; ccur=0                    # running subject cursors so steps don't repeat subjects
    for idx,st in enumerate(seqs):
        opener = (idx%2==0)                       # step1 opener, step2 check-in, ...
        body = cfg["op"] if opener else cfg["ck"]
        subs = cfg["ops"] if opener else cfg["cks"]
        vs=[]
        for j,v in enumerate(st.get("sequence_variants") or []):
            cur = ocur if opener else ccur
            vs.append({"id":v["id"],"variant_label":v.get("variant_label") or LABELS[j],
                       "subject":subs[cur%len(subs)],"email_body":body})
            if opener: ocur+=1
            else: ccur+=1
        payload.append({"id":st["id"],"seq_number":st["seq_number"],
            "seq_delay_details":{"delay_in_days":(st.get("seq_delay_details") or {}).get("delayInDays",1)},
            "seq_variants":vs})
    return payload

def check():
    prob=[]
    for cid in CAMP:
        for st in build_payload(cid):
            for v in st["seq_variants"]:
                for nm,x in (("subj",v["subject"]),("body",v["email_body"])):
                    if nested(x): prob.append(f"{cid} S{st['seq_number']}{v['variant_label']} {nm}: NESTED")
                    if "{{{" in x or "}}}" in x: prob.append(f"{cid} S{st['seq_number']}{v['variant_label']} {nm}: triple")
                blob=(v["subject"]+" "+v["email_body"]).lower()
                for w in ("free","guarantee","discount"," save "):
                    if re.search(r"\b"+w.strip()+r"\b",blob): prob.append(f"{cid} S{st['seq_number']}: spam '{w.strip()}'")
    return prob

def render(t,ind="office",addr="Scottsdale"):
    t=re.sub(r"\{\{#if emailType '==' \"personal\"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    for var in ("informalIndustry","informalAddress"):
        val=ind if var=="informalIndustry" else addr
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
        t=re.sub(r"\{\{#if "+var+r"\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=t.replace("{{first_name}}","Sam").replace("{{informalIndustry}}",ind).replace("{{informalAddress}}",addr)
    t=t.replace("%sender-firstname%","Jaxson").replace("%sender-name%","Jaxson Lancina")
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m: break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    return re.sub(r"</div>","\n",t).replace("<div>","").replace("<br>","").strip()

if __name__=="__main__":
    prob=check()
    print("validating 3 campaigns (4 steps each) ...")
    if prob: print("FAILED:"); [print("  -",p) for p in prob]; sys.exit(1)
    print("PASSED: flat spintax, spam-clean.\n")
    for cid in CAMP:
        cfg=CAMP[cid]["cfg"]
        print("="*70,f"\n{CAMP[cid]['name']}  ({cid})  ->  {cfg['co']}")
        print("-- opener --\n"+render(cfg["op"]))
        print("-- check-in --\n"+render(cfg["ck"]))
    if "--deploy" in sys.argv:
        for cid in CAMP:
            code,resp=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build_payload(cid)})
            print(f"\ndeploy {cid} {CAMP[cid]['name']}: {code} {str(resp)[:70]}")
            time.sleep(3)
    else:
        print("\n(dry run -- pass --deploy)")
