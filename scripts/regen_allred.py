#!/usr/bin/env python3
"""Allred Heating Cooling Electric — COH2-173092 (Birmingham-style copy fixes).
De-duplicates the sequences (the live campaigns were 2 messages repeated 8x) and
cleans the copy per En's Birmingham review: "Hey" not "Hello", each step distinct,
reference prior contact naturally, natural P.S., vary openers + subjects.

Reconciles each campaign down to 6 DISTINCT steps (reuses existing step + first
variant ids; omitted steps/variants are dropped by the reconcile POST).

Run:  python3 regen_allred.py            # validate + preview
      python3 regen_allred.py --deploy    # apply in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"

G1='{{#if emailType \'==\' "personal"}}{Hey|Hi} {{first_name}},{{else}}{Hey there|Hi there},{{/if}}'
SIG=("<div><br></div><div>{Best|Thanks|Talk soon},</div><div>Dan</div>"
     "<div><br></div><div>Dan Allred</div><div>Allred Heating Cooling Electric</div>")
PS=("<div><br></div><div>P.S. The estimate is free — just "
    "{send over a day that works|reply with a day that works|let me know a day that suits you}.</div>")

def P(*parts): return "".join(parts)

# ---------- 3028409  Local Businesses (direct HVAC + electrical) ----------
LOCAL=[
 {"d":1,"subj":"{HVAC or electrical work?|Heating, cooling & electrical|Anything on your list?}",
  "body":P(G1,
   "<div><br></div><div>I had a crew working nearby and passed your {place|building|location}. I {own|run} Allred Heating Cooling Electric — a local HVAC and electrical company that works with commercial spaces around {{#if informalAddress}}{{informalAddress}}{{else}}here{{/if}}, from heating and cooling to panels, wiring, and lighting.</div>",
   "<div><br></div><div>{Anything HVAC or electrical on your list right now|Any heating, cooling, or electrical work you've been meaning to get to|Is there anything HVAC or electrical we could take a look at}, or is that all handled?</div>",
   SIG,PS)},
 {"d":3,"subj":"{Following up|Quick follow-up|Circling back} on HVAC & electrical",
  "body":P("<div>{Hey {{first_name}}|Hey there|Following up}, wanted to circle back on my note from last week.</div>",
   "<div><br></div><div>Most of the shops we work with don't think about their electrical until a breaker trips or something quits — a quick once-over of your panel and wiring usually catches the small stuff before it turns into a real problem.</div>",
   "<div><br></div><div>Want me to take a look while we're in the area?</div>",SIG)},
 {"d":4,"subj":"{Before it quits on you|Staying ahead of breakdowns|Maintenance that saves the headache}",
  "body":P("<div>Hey {{first_name}}, one more idea.</div>",
   "<div><br></div><div>A lot of our commercial clients keep a simple maintenance plan going so their heating and cooling doesn't quit on the hottest or coldest day of the year. If that's something you've been meaning to set up, I can put a couple of options together for your space.</div>",
   "<div><br></div><div>Worth a look?</div>",SIG)},
 {"d":4,"subj":"{What we've done nearby|A quick overview|Happy to share}",
  "body":P("<div>Hey {{first_name}}, like I mentioned, we're already helping a handful of businesses right around you.</div>",
   "<div><br></div><div>Happy to share what we've done for them and what it would look like for your building — no pressure either way.</div>",
   "<div><br></div><div>Should I send over a short overview?</div>",SIG)},
 {"d":5,"subj":"{Timing|No rush|Should I circle back?}",
  "body":P("<div>Hey {{first_name}}, I know timing is everything with this stuff.</div>",
   "<div><br></div><div>If now isn't the right time, no worries at all — just let me know if it's worth checking back in a few months. If you'd rather I hold off, that's fine too.</div>",SIG)},
 {"d":5,"subj":"{Last note|I'll leave it here|Keep us in mind}",
  "body":P("<div>Hey {{first_name}}, I'll leave it here for now so I'm not cluttering your inbox.</div>",
   "<div><br></div><div>If any heating, cooling, or electrical work comes up down the road, keep us in mind — we're local and quick to get back to you.</div>",SIG)},
]

# ---------- 3363021  Referrals (networking / partnerships) ----------
REFER=[
 {"d":1,"subj":"{Quick intro|Connecting locally|A local hello}",
  "body":P(G1,
   "<div><br></div><div>Quick intro — I {own|run} Allred Heating Cooling Electric here in {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}} (HVAC, electrical, and preventative maintenance).</div>",
   "<div><br></div><div>Since we're both local, I try to get to know other business owners nearby. A lot of our work comes from referrals, and we're always glad to send them the other way too.</div>",
   "<div><br></div><div>Open to a quick call sometime?</div>",SIG)},
 {"d":3,"subj":"{Referrals both ways|Following up|Worth a quick chat?}",
  "body":P("<div>Hey {{first_name}}, following up on my note.</div>",
   "<div><br></div><div>Referrals are probably a big part of how we both grow. If you ever have a customer who needs heating, cooling, or electrical help, we'd take great care of them — and I'm always happy to point people your way when it comes up.</div>",
   "<div><br></div><div>Worth 10 minutes to connect?</div>",SIG)},
 {"d":4,"subj":"{A small network of locals|People worth knowing|No pitch, just connecting}",
  "body":P("<div>Hey {{first_name}}, like I mentioned, I'm putting together a small group of local businesses we know and trust enough to refer to.</div>",
   "<div><br></div><div>No sales pitch — just good people to have in your corner when a customer asks 'do you know someone who…'. Happy to grab a few minutes whenever it suits you.</div>",SIG)},
 {"d":4,"subj":"{Even just what you focus on|Mutual referrals|Keeping you in mind}",
  "body":P("<div>Hey {{first_name}}, no worries if a call's tough to fit in.</div>",
   "<div><br></div><div>Even just knowing what you focus on helps — that way when one of our customers needs it, I know exactly who to send them to. Mind if I share a bit about what we handle so it goes both ways?</div>",SIG)},
 {"d":5,"subj":"{Circling back|Leaving the door open|One more try}",
  "body":P("<div>Hey {{first_name}}, circling back one more time.</div>",
   "<div><br></div><div>If networking isn't a priority right now, all good — I'll leave the door open. If it is, just reply with a day that works and I'll keep it short.</div>",SIG)},
 {"d":5,"subj":"{I'll stop here|You've got my info|Wishing you well}",
  "body":P("<div>Hey {{first_name}}, I'll stop here so I'm not filling your inbox.</div>",
   "<div><br></div><div>If you ever want to connect, or you've got a customer who needs HVAC or electrical work, you've got my info. Wishing you a strong rest of the year.</div>",SIG)},
]

# ---------- 3541265  RE/PM (Maintenance) — property managers ----------
REPM=[
 {"d":1,"subj":"{HVAC maintenance for your properties|Keeping your buildings running|Preventative maintenance}",
  "body":P(G1,
   "<div><br></div><div>I {own|run} Allred Heating Cooling Electric — we handle HVAC and electrical for commercial and rental properties around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.</div>",
   "<div><br></div><div>For property managers, the thing that saves the most headaches is preventative maintenance — catching a failing unit or a tired panel before a tenant is calling you about it.</div>",
   "<div><br></div><div>Would it help to have us look after that side for your buildings?</div>",SIG,PS)},
 {"d":3,"subj":"{Fewer tenant calls|Ahead of the breakdowns|Following up}",
  "body":P("<div>Hey {{first_name}}, circling back on my note.</div>",
   "<div><br></div><div>We set a lot of managers up on a simple schedule — seasonal HVAC checks, filter changes, and a quick electrical once-over — so problems get caught on our visit instead of after hours.</div>",
   "<div><br></div><div>Want me to put together what that would look like across your properties?</div>",SIG)},
 {"d":4,"subj":"{One call for HVAC + electrical|Both trades, one crew|Simple setup}",
  "body":P("<div>Hey {{first_name}}, one thing managers tell us they like — heating, cooling, and electrical all handled by one crew, so it's a single call when something comes up.</div>",
   "<div><br></div><div>Happy to be that number for your portfolio. Should I send a short overview?</div>",SIG)},
 {"d":4,"subj":"{What we cover nearby|A quick example|Happy to share}",
  "body":P("<div>Hey {{first_name}}, like I mentioned, we're already looking after a few properties right around you.</div>",
   "<div><br></div><div>I can share what we do for them and what it'd look like for your buildings — no pressure either way.</div>",SIG)},
 {"d":5,"subj":"{No rush|Should I circle back?|Timing}",
  "body":P("<div>Hey {{first_name}}, no rush on this.</div>",
   "<div><br></div><div>If now's not the time, just let me know if it's worth checking back before the next season hits. Happy to work around your schedule.</div>",SIG)},
 {"d":5,"subj":"{Last note|Keep us in mind|I'll leave it here}",
  "body":P("<div>Hey {{first_name}}, I'll leave it here for now.</div>",
   "<div><br></div><div>Whenever HVAC or electrical comes up at one of your properties, keep us in mind — we're local and quick to respond.</div>",SIG)},
]

# ---------- 3541264  Commercial (Maintenance) — building owners ----------
COMM=[
 {"d":1,"subj":"{HVAC & electrical maintenance|Keeping your building running|Before it breaks down}",
  "body":P(G1,
   "<div><br></div><div>I {own|run} Allred Heating Cooling Electric — HVAC and electrical for commercial buildings around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.</div>",
   "<div><br></div><div>Most breakdowns we get called for could have been caught earlier. A regular check on your heating, cooling, and electrical usually costs a lot less than the emergency call that comes when a unit finally gives out.</div>",
   "<div><br></div><div>Would it help to get your building on a simple maintenance schedule?</div>",SIG,PS)},
 {"d":3,"subj":"{Ahead of the emergency call|Following up|Fewer surprises}",
  "body":P("<div>Hey {{first_name}}, following up on my note from last week.</div>",
   "<div><br></div><div>The idea is simple — we check your systems on a set schedule, flag anything wearing out, and fix the small stuff before it shuts you down at the worst possible time.</div>",
   "<div><br></div><div>Want me to put a plan together for your space?</div>",SIG)},
 {"d":4,"subj":"{One crew for both|HVAC + electrical together|Single point of contact}",
  "body":P("<div>Hey {{first_name}}, one thing our commercial clients like — heating, cooling, and electrical handled by the same crew, so it's one call whenever something needs attention.</div>",
   "<div><br></div><div>Happy to be that for your building. Should I send a quick overview?</div>",SIG)},
 {"d":4,"subj":"{What we do nearby|A quick example|Happy to share}",
  "body":P("<div>Hey {{first_name}}, like I mentioned, we're already maintaining a few buildings right around you.</div>",
   "<div><br></div><div>I can walk you through what that looks like and what it'd cost for your space — no pressure either way.</div>",SIG)},
 {"d":5,"subj":"{No rush|Timing|Should I check back?}",
  "body":P("<div>Hey {{first_name}}, no rush at all.</div>",
   "<div><br></div><div>If now isn't the right time, just let me know if it's worth circling back before the busy season. Glad to work around you.</div>",SIG)},
 {"d":5,"subj":"{Last note|Keep us in mind|I'll leave it here}",
  "body":P("<div>Hey {{first_name}}, I'll leave it here for now so I'm not filling your inbox.</div>",
   "<div><br></div><div>Whenever heating, cooling, or electrical comes up, keep us in mind — we're local and quick to get back to you.</div>",SIG)},
]

CAMPAIGNS={3028409:LOCAL, 3363021:REFER, 3541265:REPM, 3541264:COMM}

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
def build(cid,steps):
    _,cur=curl("GET",f"/campaigns/{cid}/sequences")
    payload=[]
    for i,cfg in enumerate(steps):
        st=cur[i] if i<len(cur) else None
        v0=(st.get("sequence_variants") or [{}])[0] if st else {}
        var={"variant_label":"A","subject":cfg["subj"],"email_body":cfg["body"]}
        if v0.get("id"): var["id"]=v0["id"]
        step={"seq_number":i+1,"seq_delay_details":{"delay_in_days":cfg["d"]},"seq_variants":[var]}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload
def render(t):
    t=re.sub(r"\{\{#if emailType.*?\}\}(.*?)\{\{else\}\}.*?\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{else\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    t=re.sub(r"\{\{#if \w+\}\}(.*?)\{\{/if\}\}",r"\1",t,flags=re.S)
    while True:
        m=re.search(r"\{([^{}]*\|[^{}]*)\}",t)
        if not m:break
        t=t[:m.start()]+m.group(1).split("|")[0]+t[m.end():]
    t=t.replace("{{first_name}}","Mike")
    t=re.sub(r"\{\{[^}]+\}\}","",t)
    return t.replace("</div>","\n").replace("<div>","").replace("<br>","\n").strip()

if __name__=="__main__":
    probs=[]
    for cid,steps in CAMPAIGNS.items():
        for i,cfg in enumerate(steps):
            for fld in ("subj","body"):
                if nested(cfg[fld]): probs.append(f"{cid} S{i+1} {fld} nested")
                if "}}}" in cfg[fld]: probs.append(f"{cid} S{i+1} {fld} triple-brace")
        # duplicate check across steps
        norms=[re.sub(r"\s+"," ",re.sub(r"\{\{[^}]+\}\}","",s['body'])) for s in steps]
        for a in range(len(norms)):
            for b in range(a+1,len(norms)):
                if norms[a]==norms[b]: probs.append(f"{cid} steps {a+1}&{b+1} identical")
    print("validation:", "PASS" if not probs else probs)
    # preview one campaign
    print("="*64,"\nPREVIEW 3028409 Local Businesses")
    for i,cfg in enumerate(LOCAL):
        print(f"\n--- STEP {i+1} (day {cfg['d']}) subj: {render(cfg['subj'])}")
        print(render(cfg["body"]))
    if "--deploy" in sys.argv and not probs:
        for cid,steps in CAMPAIGNS.items():
            c,r=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid,steps)})
            print(f"deploy {cid}: {c}")
            time.sleep(1)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences")
            print(f"  now {len(seq or [])} steps, variants/step={[len(s.get('sequence_variants') or []) for s in (seq or [])]}")
            time.sleep(1)
    else:
        print("\n(dry run)")
