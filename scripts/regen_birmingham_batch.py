#!/usr/bin/env python3
"""Birmingham-style copy fixes across 5 clients / 14 campaigns (COH2-173133/132/131/117/115).
Each client's campaigns were 2-3 unique messages repeated many times + heavy "Hello" /
"biz" / "walk-through" / "swing by". Reconciles every campaign to 6 DISTINCT steps in the
client's own voice: "Hey"/"Hi" not "Hello", "company" not "biz", no high-friction
"swing by/walk-through", natural P.S., prior contact referenced naturally, varied subjects.

Run:  python3 regen_birmingham_batch.py            # validate + preview
      python3 regen_birmingham_batch.py --deploy    # apply in place
"""
import sys, json, subprocess, time, re
KEY="417795c1-5d23-4490-8917-3525793920dd_m87528t"; BASE="https://server.smartlead.ai/api/v1"

G ='{{#if emailType \'==\' "personal"}}{Hey|Hi} {{first_name}},{{else}}{Hey|Hi} there,{{/if}}'
GH='{{#if emailType \'==\' "personal"}}{Hi|Hey} {{first_name}},{{else}}{Hi|Hey} there,{{/if}}'  # Hi-first (Amparan)
def P(*x): return "".join(x)
DELAYS=[1,3,4,4,5,5]

# ---- signatures / PS ----
def sig(co, tag="%sender-firstname%"): return f"<div><br></div><div>{{Best|Thanks|Talk soon}},</div><div>{tag}</div><div>{co}</div>"
SIG_RS=sig("Rolling Suds of Orland Park"); SIG_CM=sig("Connect Mechanical")
SIG_PF=sig("Precision Flooring Inc"); SIG_CS=sig("Cassidy Plumbing &amp; Heating")
SIG_AM="<div><br></div><div>Best regards,</div><div>Phillip Alvarado</div><div>Amparan Flooring</div>"
PS_EST="<div><br></div><div>P.S. The estimate is free — just {send over a day that works|reply with a day that works|let me know a day that suits you}.</div>"
PS_BID="<div><br></div><div>P.S. Send over your next set of plans and I'll get you a competitive number quickly.</div>"
PS_CAP="<div><br></div><div>P.S. Happy to send our capabilities and references whenever it's useful.</div>"

def D(*paras): return "".join(f"<div><br></div><div>{p}</div>" for p in paras)

# ============================= ROLLING SUDS (pressure washing) =============================
RS_LOCAL=[
 (G+D("I was over by your {building|storefront|location} recently and noticed the exterior could use a refresh. We run Rolling Suds of Orland Park — commercial pressure washing, soft washing, and window washing for businesses around {{#if informalAddress}}{{informalAddress}}{{else}}here{{/if}}.","First impressions matter, and a clean exterior goes a long way. Anything you've been meaning to get cleaned up?")+SIG_RS+PS_EST, "{your building exterior|exterior cleaning|a quick question about your storefront}"),
 ("<div>Hey {{first_name}}, wanted to follow up on my note from last week.</div>"+D("Sidewalks, entrances, and dumpster areas build up grime the fastest — most owners don't notice until a customer does. We can knock that out in a single visit.","Want me to take a look and put a number together?")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, one more idea.</div>"+D("A lot of the businesses we work with set up a seasonal clean so the building stays sharp year-round instead of letting it pile up. Easy to schedule around your hours.","Worth a quick look?")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we're already cleaning a few places right around you.</div>"+D("Happy to share what we did for them and what it'd cost for your spot — no pressure either way.","Should I send a quick quote?")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, no rush on this.</div>"+D("If it's not the right time, just let me know if it's worth circling back before the busy season. Happy to work around you.")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now so I'm not cluttering your inbox.</div>"+D("Whenever the exterior needs a refresh — pressure washing, soft washing, or windows — keep us in mind. We're local and quick to get back to you.")+SIG_RS, ""),
]
RS_REPM=[
 (G+D("I work with a lot of property managers around {{#if informalAddress}}{{informalAddress}}{{else}}here{{/if}} on exterior cleaning. We run Rolling Suds of Orland Park — commercial pressure washing, soft washing, and window washing.","For managed properties, the exterior is what tenants and prospects see first. Do you have a crew you use for that, or is it handled case by case?")+SIG_RS+PS_EST, "{your properties' exterior|exterior upkeep|keeping your buildings sharp}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("Sidewalks, breezeways, entrances, and dumpster pads are usually the first to show wear across a portfolio. We can get on a schedule so it's handled before tenants flag it.","Want me to put together pricing for a property or two?")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, one thing managers tell us they like — one call covers pressure washing, soft washing, and windows across all their sites, so it's not a different vendor for each.</div>"+D("Happy to be that for your portfolio. Worth a quick call?")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we're already handling exteriors for a few properties nearby.</div>"+D("I can share what we do for them and what it'd look like across your buildings — no pressure either way.")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, no rush at all.</div>"+D("If now isn't the time, just let me know if it's worth checking back before spring turnover. Glad to work around your schedule.")+SIG_RS, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever a property needs the exterior cleaned up, keep us in mind — we're local, insured, and quick to respond.")+SIG_RS, ""),
]
# ============================= CONNECT MECHANICAL (compressed air piping) =============================
CM=[
 (G+D("Quick intro — I run Connect Mechanical. We design and install compressed air distribution systems for manufacturing plants and machine shops using aluminum pipe (fast to install, no rust, easy to modify).","Whether you're running new lines, expanding, or fixing leaks that are killing your pressure, we can handle it. Is compressed air on your radar right now?")+SIG_CM+PS_CAP, "{compressed air piping|your compressed air system|a reliable air-piping sub}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("Most shops we work with are losing more air (and money) to leaks and undersized lines than they realize. A quick look at your setup usually finds it fast.","Want me to take a look at your layout?")+SIG_CM, ""),
 ("<div>Hey {{first_name}}, one more note — for GCs and plant teams, the value is a clean, code-right install that doesn't hold up the rest of the job. Aluminum goes in fast and reworks easily if the layout changes.</div>"+D("Worth a quick call to talk through a project?")+SIG_CM, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we're already working with a few plants and shops in the area.</div>"+D("Happy to share what we've done for them and how we'd approach yours — no pressure either way.")+SIG_CM, ""),
 ("<div>Hey {{first_name}}, no rush on timing.</div>"+D("If you've got a project coming up — new lines, an expansion, or a leak problem — just let me know and I'll keep it short.")+SIG_CM, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever compressed air piping comes up — new install, expansion, or repairs — keep Connect Mechanical in mind. Quick to respond and easy to work with.")+SIG_CM, ""),
]
# ============================= AMPARAN FLOORING (commercial flooring sub) =============================
def AM(intro, ps=PS_CAP, tail=None):
    steps=[(GH+D(intro)+SIG_AM+ps, "{a dependable flooring sub|flooring for your projects|adding a flooring partner}")]
    return steps
AM_GC=[
 (GH+D("I'm Phillip with Amparan Flooring, a commercial flooring contractor serving Central California. We install resilient tile and sheet, carpet, epoxy, hardwood, rubber, and safety flooring — plus moisture mitigation and floor prep — for GCs on healthcare, education, municipal, and commercial projects.","If you're ever looking to add a dependable flooring sub to your bid list, I'd be glad to be an option. Anything coming up we could bid?")+SIG_AM+PS_CAP, "{a dependable flooring sub|flooring subcontractor for your bids|adding a flooring sub}"),
 ("<div>Hi {{first_name}}, following up on my note.</div>"+D("What GCs tell us they value most is a flooring sub who hits the schedule and doesn't create punch-list headaches. That's what we aim for on every job.","Want me on your next bid?")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, one more note — we handle the full scope in-house (prep, moisture mitigation, and install), so you're not juggling multiple subs for the floor.</div>"+D("Worth a quick call to talk through how we'd fit your projects?")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, like I mentioned, we're already working with several GCs on projects around the region.</div>"+D("Glad to share references and recent work so you can see the quality before we ever bid — no pressure either way.")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, no rush on this.</div>"+D("If you've got flooring scope on an upcoming project, send it my way and I'll get you a competitive number quickly.")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, I'll leave it here for now.</div>"+D("Whenever you need a flooring sub on a bid, keep Amparan in mind — dependable, full-scope, and easy to work with.")+SIG_AM, ""),
]
AM_PM=[
 (GH+D("I'm Phillip with Amparan Flooring, a commercial flooring contractor in Central California. We install tile, carpet, LVT, epoxy, hardwood, and safety flooring, and handle moisture mitigation and prep.","For property teams, we help with common-area updates, unit turnovers, and larger re-floors. Do you have a flooring contractor you rely on, or is it handled case by case?")+SIG_AM+PS_CAP, "{flooring for your properties|flooring turnovers & common areas|a flooring partner}"),
 ("<div>Hi {{first_name}}, following up.</div>"+D("Turnovers and common-area floors are where timing matters most — we schedule tight so units get back online and common spaces aren't torn up longer than they need to be.","Want pricing on a property or two?")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, one thing managers appreciate — one flooring partner across the portfolio instead of chasing a different installer for each building.</div>"+D("Happy to be that for your properties. Worth a quick call?")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, like I mentioned, we already work with a few property groups in the area.</div>"+D("Glad to share references and what it'd look like for your buildings — no pressure either way.")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, no rush at all.</div>"+D("If a turnover or common-area project is coming, send it over and I'll get you a number quickly.")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, I'll leave it here for now.</div>"+D("Whenever flooring comes up across your properties, keep Amparan in mind — dependable and easy to work with.")+SIG_AM, ""),
]
AM_COMM=[
 (GH+D("I'm Phillip with Amparan Flooring, a commercial flooring contractor in Central California. We install tile, carpet, LVT, epoxy, hardwood, rubber, and safety flooring, plus moisture mitigation and floor prep.","If your space is due for new flooring — worn carpet, dated tile, or a full refresh — we can handle it start to finish. Anything you've been thinking about updating?")+SIG_AM+PS_CAP, "{new flooring for your space|flooring for your business|a flooring refresh}"),
 ("<div>Hi {{first_name}}, following up on my note.</div>"+D("We work around your hours so the floor gets done without shutting you down — evenings or phased areas if needed.","Want me to put together options and a quote?")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, one more note — we handle prep and moisture issues in-house, which is usually what makes or breaks how long a commercial floor holds up.</div>"+D("Worth a quick look at your space?")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, like I mentioned, we're already doing work for businesses nearby.</div>"+D("Glad to share examples and what it'd cost for your space — no pressure either way.")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, no rush on this.</div>"+D("If new flooring is on the list this year, send over what you're thinking and I'll get you a number.")+SIG_AM, ""),
 ("<div>Hi {{first_name}}, I'll leave it here for now.</div>"+D("Whenever flooring is on your radar, keep Amparan in mind — full-scope, dependable, and easy to work with.")+SIG_AM, ""),
]
# ============================= PRECISION FLOORING =============================
PF_HOA=[
 (G+D("We're a local, family-run flooring company — hardwood, laminate, vinyl, and hard-surface — working with HOAs and property teams around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.","For condo communities, we handle hallways, common areas, and unit turnovers. Do you have a flooring company you rely on, or is it handled case by case?")+SIG_PF+PS_EST, "{flooring for your communities|hard-surface flooring for HOAs|common areas & unit turnovers}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("Common areas and hallways take a beating, and turnovers need to move fast. We schedule tight so units get back online and shared spaces aren't torn up long.","Want pricing on a community or two?")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, one thing boards and managers like — one flooring company across all the buildings instead of a different installer each time.</div>"+D("Happy to be that for your communities. Worth a quick call?")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we already work with a few communities nearby.</div>"+D("Glad to share references and what it'd look like for yours — no pressure either way.")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, no rush at all.</div>"+D("If a project or turnover is coming, send it over and I'll get you a number quickly.")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever flooring comes up across your communities, keep Precision in mind — reliable and easy to work with.")+SIG_PF, ""),
]
PF_RES=[
 (G+D("We're a local, family-run flooring company — hardwood, laminate, vinyl, and hard-surface — here in {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.","If any rooms are due for new floors — worn carpet, dated laminate, or a full update — we'd be glad to help. Anything you've been thinking about?")+SIG_PF+PS_EST, "{new floors for your home|hardwood & vinyl flooring|a flooring refresh}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("Most of our jobs wrap up quicker than folks expect, and we keep the mess to a minimum. Happy to walk you through options that fit the room and the budget.","Want me to put a quote together?")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, one more idea — if you're deciding between materials, I can bring samples so you can see how hardwood, laminate, and vinyl actually look in your space.</div>"+D("Worth a quick visit?")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we're already doing floors for a few homes nearby.</div>"+D("Glad to share photos and what it'd cost for your place — no pressure either way.")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, no rush at all.</div>"+D("If new floors are on the list this year, just let me know and I'll get you a number.")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever you're ready to update the floors, keep Precision in mind — local, family-run, and easy to work with.")+SIG_PF, ""),
]
PF_COMM=[
 (G+D("We're a local flooring company — hardwood, laminate, vinyl, and hard-surface — working with businesses around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}.","If your space is due for new flooring — worn carpet, scuffed tile, or a full refresh — we can handle it around your hours. Anything you've been meaning to update?")+SIG_PF+PS_EST, "{flooring for your business|commercial flooring|a flooring update}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("We work evenings or in phases so the floor gets done without shutting you down. Clean, on schedule, and done right.","Want me to put options and a quote together?")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, one more note — good prep is what makes a commercial floor last. We don't cut corners there, which is why ours hold up.</div>"+D("Worth a quick look at your space?")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we're already doing work for businesses nearby.</div>"+D("Glad to share examples and pricing for your space — no pressure either way.")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, no rush on this.</div>"+D("If flooring is on the list this year, send over what you're thinking and I'll get you a number.")+SIG_PF, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever flooring is on your radar, keep Precision in mind — reliable and easy to work with.")+SIG_PF, ""),
]
# ============================= CASSIDY PLUMBING & HEATING =============================
CS_REST=[
 (G+D("We're a local plumbing and HVAC company that works with restaurants around {{#if informalAddress}}{{informalAddress}}{{else}}here{{/if}} — drains and grease lines, water heaters, and keeping the kitchen and dining room comfortable.","When a line clogs or the AC quits mid-service, it's a bad day. Do you have someone you call, or is it whoever's available?")+SIG_CS+PS_EST, "{kitchen plumbing & HVAC|restaurant plumbing help|keeping your kitchen running}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("Grease lines and floor drains are the ones that back up at the worst possible time. A regular cleaning keeps you out of a mid-rush emergency — and out of trouble on an inspection.","Want me to take a look at your setup?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, one thing owners like — plumbing and HVAC handled by the same crew, so it's one call whether it's a drain, a water heater, or the AC.</div>"+D("Happy to be that number for you. Worth a quick call?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we already work with a few restaurants nearby.</div>"+D("Glad to share what we do for them and what it'd look like for your place — no pressure either way.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, no rush at all.</div>"+D("If now's not the time, just let me know if it's worth circling back. And if something breaks in the meantime, we're quick to respond.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever plumbing or HVAC comes up in your kitchen or dining room, keep Cassidy in mind — local and quick when it counts.")+SIG_CS, ""),
]
CS_GC=[
 (G+D("Quick question — do you have a plumbing and HVAC sub you're happy with, or is that ever a scramble on a job? We run Cassidy Plumbing &amp; Heating, working with GCs around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}} on commercial builds and tenant improvements.","Happy to be your go-to or your backup for the mechanical scope.")+SIG_CS+PS_BID, "{a reliable plumbing & HVAC sub|mechanical sub for your projects|plumbing/HVAC on your builds}"),
 ("<div>Hey {{first_name}}, following up.</div>"+D("What GCs tell us they value is a mechanical sub who hits the schedule and doesn't leave a punch-list mess. That's what we aim for every job.","Want us on your next bid?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, one more note — plumbing and HVAC under one sub means one point of contact for the whole mechanical scope instead of coordinating two trades.</div>"+D("Worth a quick call to see if we'd fit your projects?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we're already working with a few GCs in the area.</div>"+D("Glad to share references and recent work so you can see the quality before we bid — no pressure either way.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, no rush.</div>"+D("If you've got mechanical scope on an upcoming project, send it my way and I'll get you a competitive number quickly.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever you need a plumbing and HVAC sub on a bid, keep Cassidy in mind — dependable and easy to work with.")+SIG_CS, ""),
]
CS_COMM=[
 (G+D("I noticed your property around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}}. We're a local plumbing and HVAC company working with commercial spaces — maintenance, repairs, and emergency service.","Most owners don't think about it until something quits. Do you have a company you call, or is it handled as things come up?")+SIG_CS+PS_EST, "{your building's plumbing & HVAC|commercial plumbing/HVAC|keeping your systems running}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("A lot of what shuts a building down — a failing water heater, a slow leak, an AC on its last legs — shows warning signs first. A quick once-over usually catches it before it's an emergency.","Want me to take a look?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, one thing our commercial clients like — plumbing and HVAC from one crew, so it's a single call whatever comes up.</div>"+D("Happy to be that for your building. Worth a quick call?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we already work with a few businesses nearby.</div>"+D("Glad to share what we do for them and what it'd look like for you — no pressure either way.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, no rush at all.</div>"+D("If now isn't the time, just let me know if it's worth circling back. And if something breaks, we're quick to respond.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever plumbing or HVAC comes up, keep Cassidy in mind — local and quick when it counts.")+SIG_CS, ""),
]
CS_REPM=[
 (G+D("We work with property managers around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}} on plumbing and HVAC — maintenance, repairs, and emergency service.","For managed properties, the goal is catching the leak or the failing unit before a tenant is calling you about it. Do you have a company you rely on, or is it handled case by case?")+SIG_CS+PS_EST, "{plumbing & HVAC for your properties|fewer tenant calls|building systems handled}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("We set a lot of managers up on a simple schedule — seasonal HVAC checks and a plumbing once-over — so problems get caught on our visit instead of after hours.","Want me to put together what that'd look like for your properties?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, one thing managers like — plumbing and HVAC under one crew, so it's a single call across all your buildings.</div>"+D("Happy to be that for your portfolio. Worth a quick call?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we already look after a few properties nearby.</div>"+D("Glad to share what we do for them and what it'd look like for your buildings — no pressure either way.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, no rush at all.</div>"+D("If now isn't the time, just let me know if it's worth checking back before the next season. And if something breaks, we're quick to respond.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever plumbing or HVAC comes up at one of your properties, keep Cassidy in mind — quick and reliable.")+SIG_CS, ""),
]
CS_FAC=[
 (G+D("We're a local plumbing and HVAC company that works with commercial facilities around {{#if informalAddress}}{{informalAddress}}{{else}}the area{{/if}} — maintenance, repairs, and emergency service.","In a facility, downtime is expensive, and most failures give warning first. Do you have a company you call, or is it handled as things come up?")+SIG_CS+PS_EST, "{facility plumbing & HVAC|keeping your facility running|mechanical service for your facility}"),
 ("<div>Hey {{first_name}}, following up on my note.</div>"+D("A regular check on your plumbing and HVAC catches the failing water heater, the slow leak, or the tired rooftop unit before it takes a system down mid-day.","Want me to take a look at your setup?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, one thing facility teams like — plumbing and HVAC from one crew, so it's a single call and one point of contact for the whole building.</div>"+D("Happy to be that for your facility. Worth a quick call?")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, like I mentioned, we already service a few facilities nearby.</div>"+D("Glad to share what we do for them and how we'd approach yours — no pressure either way.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, no rush at all.</div>"+D("If now isn't the time, just let me know if it's worth circling back. And if something breaks, we're quick to respond.")+SIG_CS, ""),
 ("<div>Hey {{first_name}}, I'll leave it here for now.</div>"+D("Whenever plumbing or HVAC comes up in your facility, keep Cassidy in mind — quick and reliable when it counts.")+SIG_CS, ""),
]

CAMPAIGNS={
 3437318:RS_LOCAL, 3437334:RS_REPM,
 3404060:CM,
 3484298:AM_GC, 3484297:AM_PM, 3484296:AM_COMM,
 3209399:PF_HOA, 3153219:PF_RES, 3148871:PF_COMM,
 3475752:CS_REST, 3209607:CS_GC, 3209575:CS_COMM, 3209563:CS_REPM, 3634184:CS_FAC,
}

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
    cur=cur or []
    payload=[]
    for i,(body,subj) in enumerate(steps):
        st=cur[i] if i<len(cur) else None
        v0=(st.get("sequence_variants") or [{}])[0] if st else {}
        var={"variant_label":"A","subject":subj,"email_body":body}
        if v0.get("id"): var["id"]=v0["id"]
        step={"seq_number":i+1,"seq_delay_details":{"delay_in_days":DELAYS[i]},"seq_variants":[var]}
        if st and st.get("id"): step["id"]=st["id"]
        payload.append(step)
    return payload

if __name__=="__main__":
    probs=[]
    for cid,steps in CAMPAIGNS.items():
        if len(steps)!=6: probs.append(f"{cid} has {len(steps)} steps")
        norms=[re.sub(r"\s+"," ",re.sub(r"\{\{[^}]+\}\}","",b)) for b,_ in steps]
        for a in range(len(norms)):
            for b in range(a+1,len(norms)):
                if norms[a]==norms[b]: probs.append(f"{cid} steps {a+1}&{b+1} identical")
        for i,(body,subj) in enumerate(steps):
            if nested(body) or nested(subj) or "}}}" in body: probs.append(f"{cid} S{i+1} nested/triple")
            for bad in ("Hello","walk-through","walkthrough","swing by"," biz "):
                if bad.lower() in body.lower(): probs.append(f"{cid} S{i+1} has '{bad}'")
    print("validation:", "PASS" if not probs else probs[:12])
    if "--deploy" in sys.argv and not probs:
        for cid,steps in CAMPAIGNS.items():
            c,r=curl("POST",f"/campaigns/{cid}/sequences",{"sequences":build(cid,steps)})
            time.sleep(1)
            _,seq=curl("GET",f"/campaigns/{cid}/sequences")
            seq=seq or []
            bodies=[(s.get("sequence_variants") or [{}])[0].get("email_body","") for s in seq]
            dup=sum(1 for i in range(len(bodies)) for j in range(i+1,len(bodies)) if bodies[i]==bodies[j])
            hello=sum(b.count("Hello") for b in bodies)
            print(f"deploy {cid}: post={c} -> {len(seq)} steps, dup={dup}, Hello={hello}")
            time.sleep(0.6)
    else:
        print("(dry run — pass --deploy)")
