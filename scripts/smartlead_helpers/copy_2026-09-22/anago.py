from common import *
CO="Anago of Portland"
AREA="{{#if informalAddress}}{{informalAddress}}{{else}}the Portland area{{/if}}"
YOURS="your {{#if informalIndustry}}{{informalIndustry}}{{else}}business{{/if}}"
CTA1="{Would it help if I put together a quote for your space?|I would be glad to put together a quote for your space. Would that be useful?|If it would help, I can put together pricing for your space. Would you like me to?}"
CTA2="{Would a quote be useful?|Should I put together pricing for you?|Would it help if I sent over pricing?}"
WALK="{Would a short visit this week or next work for you?|Would sometime this week or next work for a short walkthrough?|Would you be open to a short walkthrough in the next week or two?}"
RIGHT=("{is there someone else who handles cleaning for your space?|should I be speaking with someone else about cleaning for your building?|would someone else on your team be the right person to talk to about cleaning?}",
       "{If so, I would be grateful for a name.|If so, I would appreciate being pointed in the right direction.|If so, a name would be a big help.}")
LATER=("{if cleaning comes up for review|if you decide to look at your cleaning|if your cleaning contract comes up for renewal} {later this year|down the line|in the coming months}, {I would be glad to put together a quote|I am glad to put pricing together for you}.",
       "{You can reply to this email any time and I will get it started.|A reply to this email any time is all it takes, and I will put it together.}")

def campaign(aud):
    s1=[body(CO,*v) for v in aud["s1"]]
    s2=[body(CO,*v) for v in aud["s2"]]
    s3=[body(CO,*v) for v in aud["s3"]]
    s4=[body(CO,*v) for v in aud.get("s4",[RIGHT,LATER])]
    return [step(1,1,s1,aud["subj1"]),step(2,4,s2),step(3,7,s3,aud["subj3"]),step(4,5,s4)]

COMMERCIAL={
 "subj1":["{office cleaning|commercial cleaning|cleaning quote|janitorial service|after-hours cleaning}",
          "{cleaning for your space|office cleaning|commercial cleaning|cleaning schedule}",
          "{cleaning quote|janitorial quote|cleaning pricing|commercial cleaning}",
          "{cleaning comparison|cleaning quote|janitorial pricing|office cleaning}",
          "{cleaning crew|commercial cleaning|janitorial service|cleaning schedule}"],
 "s1":[
  ["{found|came across} "+YOURS+" while {looking into|researching} {businesses|companies} in "+AREA+". I'm with Anago of Portland, and we {handle|take care of} {recurring|scheduled} {commercial cleaning|janitorial work} for {offices, showrooms and fitness spaces|offices, warehouses and event spaces|offices and commercial buildings} {across the metro|around Portland|throughout the Portland area}.",
   "{Our crews work|We work} {after hours|outside your business hours|once your team has left for the day}, so {your day is not interrupted|your staff and customers are not disrupted|the day runs as usual}.",
   CTA1],
  ["I'm with Anago of Portland. We {clean|look after} {offices, showrooms and fitness spaces|offices, warehouses and other commercial buildings|commercial spaces of all kinds} {across|around|throughout} {the Portland metro|Portland and the surrounding cities|the Portland area} on {nightly|weekly|custom} schedules.",
   "{Each account starts with|We start every account with} {a clear scope of what gets cleaned and how often|an agreed checklist for the space}, {so you always know what you are paying for|so there are no surprises later}.",
   CTA1],
  ["who {handles|takes care of} the cleaning at your {space|building|facility} {right now|at the moment|these days}? I'm with Anago of Portland, and we {handle|provide} {recurring|scheduled} {commercial cleaning|janitorial service} for businesses in "+AREA+".",
   "{If it would be useful to have a second price to compare,|If you would like a second number to compare against what you pay now,} {I can put together a quote for your space|I would be glad to send over pricing}.",
   "{Would that help?|Would that be useful?|Should I put it together?}"],
  ["{a lot of|many} {businesses|offices} {we talk to|we speak with} {have not compared cleaning prices in a while|have had the same cleaning arrangement for years}, {and it is worth checking now and then|and a fresh quote is an easy way to check the price is still right}.",
   "I'm with Anago of Portland. {I can put together|We can put together} a {rough price|quote} for your {space|building} {from a few details over email|from a short description of the space}, and {firm it up with a walkthrough later|confirm it with a short walkthrough if you want one}.",
   "{Would that be useful?|Would that help?|Should I put one together?}"],
  ["{when|if} {a cleaning crew|a cleaning company} {starts missing things|becomes inconsistent|stops sticking to the schedule}, it {usually|tends to} {fall to|land on} {whoever runs the office|the person who manages the building|someone on your team} to {chase it|sort it out}.",
   "I'm with Anago of Portland. We {handle|take on} {recurring commercial cleaning|janitorial service} {around Portland|across the metro} and {agree a clear scope up front|set out exactly what gets done and when}, {so there is nothing to chase|so the standard stays where you want it}.",
   CTA1]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {our crews come in after hours|we work after hours}, so {there is no disruption to your day|your team will not be interrupted|nothing gets in the way of your work}.","{I would be glad to|I can} {send over pricing|put a quote together} {if it would help|for your space}."],
  ["{a quote only needs|pricing only takes} {a couple of details|a few details}: {roughly how big the space is and how often you would want it cleaned|the rough size of the space and how often it needs cleaning}.","{If you send those over, I will get a number back to you quickly.|Send me those and I will have pricing back to you quickly.}"],
  ["{we also handle|we can also take care of} {floors, restrooms and break rooms|restrooms, floors and common areas} {on the same visit|as part of the same schedule}, {so you are not managing separate vendors|so it all stays with one company}.",CTA2]],
 "subj3":["{cleaning walkthrough|janitorial quote|cleaning for your space|nightly cleaning}",
          "{cleaning standard|commercial cleaning|office cleaning|cleaning quote}",
          "{cleaning schedule|janitorial schedule|nightly cleaning|weekly cleaning}"],
 "s3":[
  ["I'm with Anago of Portland, and we {clean|look after} {offices and commercial spaces|businesses} in "+AREA+".","{If you are open to it,|If it would be useful,} I {could|can} {come by for a short walkthrough|take a quick look at the space} and {put together accurate pricing|give you an exact price} {from there|afterwards}.",WALK],
  ["{a lot of|many} {businesses|offices} {come to us|switch to us} {after their last cleaning company became inconsistent|when their current cleaning stops meeting the standard they want}.","{If your current cleaning is not where you want it,|If that sounds familiar,} {I would be glad to|I can} {come by for a short walkthrough|take a quick look at the space} and {send over a quote|put numbers together}.","{Would that be worth a few minutes?|Would you be open to that?|Would that work for you?}"],
  ["{do you have|is there} a {set|regular} cleaning schedule {in place|for the space} {right now|at the moment}? {We build schedules around|Our schedules are built around} {each building's hours|how each space is used}, {from nightly to weekly|anywhere from nightly to once a week}.","{I would be glad to|I can} {come by for a short walkthrough|take a quick look} and {put together a quote|send pricing} {that fits your hours|built around how your space is used}.","{Would that be helpful?|Would you be open to it?|Would that work?}"]]}

PMRE={
 "subj1":["{property cleaning|common area cleaning|cleaning vendor|commercial cleaning}",
          "{cleaning vendor|property cleaning|janitorial service|cleaning quote}",
          "{cleaning for your properties|common area cleaning|cleaning vendor|janitorial quote}",
          "{move-out cleaning|turnover cleaning|property cleaning|cleaning vendor}",
          "{cleaning quote|commercial cleaning|cleaning vendor|janitorial service}"],
 "s1":[
  ["I'm with Anago of Portland. We {handle|take care of} {recurring commercial cleaning|janitorial service} for {office buildings, common areas and commercial properties|commercial properties and shared spaces} {across the Portland metro|around Portland and the surrounding cities}.",
   "{We can take on|We cover} {regular common area cleaning|scheduled cleaning of lobbies, hallways and restrooms} as well as {one-off cleans when a space turns over|move-out cleans between tenants}, {all under one vendor|with one point of contact}.",
   "{Would it help to have us as a cleaning option for the properties you work with?|Would it be useful to add us as a cleaning vendor?|Would it help if I sent over how we usually set this up?}"],
  ["who do you {usually|normally} {call|use} for {commercial cleaning|cleaning} on the properties you work with? I'm with Anago of Portland, and we {cover|serve} {Portland and the surrounding cities|the Portland metro}.",
   "{If it would help to have another option on hand,|If you would like a second vendor to call on,} {I would be glad to send over our details and pricing|I can send over how we work and what it typically costs}.",
   "{Would that be useful?|Would that help?|Should I send it over?}"],
  ["{when a commercial space turns over|between tenants}, {the cleaning usually needs to happen quickly|there is usually a tight window to get the space cleaned}. I'm with Anago of Portland, and we {handle|take on} {move-out and turnover cleans|turnover cleaning} as well as {recurring service|regular scheduled cleaning} {around Portland|across the metro}.",
   "{Would it be useful to have us on call for the next one?|Would it help to have us lined up for your next turnover?|Would it help to keep our details for the next one?}"],
  ["I'm with Anago of Portland. We {work with|clean for} {commercial property owners and managers|people who look after commercial buildings} {across the Portland metro|around Portland}, {on nightly, weekly or one-off schedules|on whatever schedule each building needs}.",
   "{Every account starts with|We begin each account with} {an agreed scope for the building|a clear list of what gets cleaned and how often}, {so tenants get a consistent standard|so the standard stays consistent from month to month}.",
   "{Would it help if I put together a quote for one of your properties?|I would be glad to price out one of your buildings. Would that be useful?}"],
  ["{is commercial cleaning|is cleaning} something you {arrange|handle} for {the properties you work with|your buildings}, or {does each tenant arrange their own|is it left to the tenants}? I'm with Anago of Portland, and we {cover|work across} {the Portland metro|Portland and the surrounding cities}.",
   "{If it is something you look after,|If you do handle it,} {I would be glad to send over pricing|I can put a quote together for a building}.",
   "{Would that be useful?|Would that help?}"]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {we can start with a single building|we are glad to start with one property} {so you can see the standard before committing to more|before anything longer term}.",CTA2],
  ["{a quote only needs|pricing only takes} {a few details|a couple of details}: {the rough size of the building and how often you want it cleaned|roughly how much space there is and how often it needs cleaning}.","{If you send those over, I will get a number back to you quickly.|Send me those and I will have pricing back to you quickly.}"],
  ["{we also handle|we can also take care of} {floor care, restrooms and common areas|lobbies, restrooms and floors} {on the same schedule|as part of the same service}, {so you are not managing several vendors|so it stays with one company}.",CTA2]],
 "subj3":["{cleaning walkthrough|building cleaning|cleaning quote|property cleaning}",
          "{cleaning vendor|commercial cleaning|janitorial quote|cleaning standard}",
          "{turnover cleaning|move-out cleaning|cleaning schedule|property cleaning}"],
 "s3":[
  ["I'm with Anago of Portland, and we {clean|look after} {commercial buildings and shared spaces|offices and commercial properties} {across the metro|around Portland}.","{If you are open to it,|If it would be useful,} I {could|can} {walk through one of your buildings|take a look at one of your properties} and {put together accurate pricing|give you an exact price} {from there|afterwards}.",WALK],
  ["{a lot of|many} {property managers|building owners} {bring us in|switch to us} {after a cleaning vendor became inconsistent|when tenants start noticing the cleaning}.","{If that has come up on any of your buildings,|If any of your properties could use a better standard,} {I would be glad to|I can} {walk through the space|take a quick look} and {send over a quote|put numbers together}.","{Would that be worth a few minutes?|Would you be open to that?|Would that work for you?}"],
  ["{do you have|is there} {a cleaning vendor you rely on for turnovers|someone you call for turnover cleans} {right now|at the moment}? {We can turn a space around|We handle move-out cleans} {on short notice when a tenant leaves|between tenants on tight timelines}.","{I would be glad to|I can} {walk through a space with you|come by for a short visit} and {put together pricing|send over a quote}.","{Would that be helpful?|Would you be open to it?|Would that work?}"]]}

CONSTR={
 "subj1":["{post-construction cleaning|construction cleanup|final clean|cleaning subcontractor}",
          "{construction cleanup|final cleaning|site cleaning|post-construction cleaning}",
          "{cleaning sub|construction cleanup|final clean|post-construction cleaning}",
          "{handover cleaning|final clean|construction cleanup|cleaning sub}",
          "{post-construction cleaning|cleaning subcontractor|site cleanup|final cleaning}"],
 "s1":[
  ["{found|came across} your company while {looking into|researching} {contractors|builders} in "+AREA+". I'm with Anago of Portland, and we {handle|take on} {post-construction cleaning|construction cleanup and final cleans} for {commercial projects|builders and contractors} {across the metro|around Portland}.",
   "{We clean up|We take care of} {dust, debris and finishes|dust, debris and final detailing} {so the space is ready for handover|before the client walks through}, and we {work to your schedule|plan around your timeline}.",
   "{Would it help to have us as an option on your next project?|Would it be useful to add us as a cleaning subcontractor?|Would it help if I sent over how we usually price a final clean?}"],
  ["I'm with Anago of Portland. We {do|handle} {post-construction and final cleans|construction cleanup} for {general contractors and builders|contractors} {across the Portland metro|around Portland and the surrounding cities}.",
   "{We can come in|We can schedule} {in phases as trades finish|for a rough clean and then a final clean before handover}, {so the space is ready when your client arrives|so your walkthrough goes smoothly}.",
   "{Would it help to have us bid your next project?|Would it be useful to get a price on your next final clean?}"],
  ["who {usually handles|do you usually use for} the final clean before {a project is handed over|handover} {right now|these days}? I'm with Anago of Portland, and we {do|handle} {post-construction cleaning|construction cleanup} {around Portland|across the metro}.",
   "{If it would help to have another option,|If you would like a second company to call on,} {I would be glad to price your next project|I can put a quote together for an upcoming job}.",
   "{Would that be useful?|Would that help?}"],
  ["{when a project is running close to handover|near the end of a project}, the {final clean|cleanup} is {usually|often} {one of the last things to line up|the part with the least room in the schedule}. I'm with Anago of Portland, and we {handle|take on} {post-construction cleaning|final cleans} for {contractors|builders} {around Portland|across the metro}.",
   "{Would it help to have us lined up for your next one?|Would it be useful to keep our details for your next handover?}"],
  ["I'm with Anago of Portland. {Besides|Alongside} {recurring commercial cleaning|our regular commercial work}, we {take on|handle} {post-construction cleanup|final cleans} for {commercial builds and tenant improvements|new builds and remodels} {around Portland|across the metro}.",
   "{If you send over the scope of an upcoming project,|If you have a project coming up,} {I would be glad to put together a price|I can put together a quote for the cleanup}.",
   "{Would that be useful?|Would that help?}"]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {we can also take on the recurring cleaning once the building is occupied|once the space is handed over, we can stay on for regular cleaning}, {if your client needs it|which some clients appreciate}.","{I would be glad to|I can} {price your next project|put a quote together} {if it would help|for an upcoming job}."],
  ["{a quote only needs|pricing only takes} {a few details|a couple of details}: {the rough size of the project and when you expect handover|the square footage and the expected handover date}.","{If you send those over, I will get a number back to you quickly.|Send me those and I will have pricing back to you quickly.}"],
  ["{we can do|we handle} {a rough clean between trades and a final clean before handover|both the rough clean and the final detail clean}, {so the space is ready for your walkthrough|so there is nothing left for your team to deal with}.","{Would a quote be useful?|Should I price your next project?|Would it help if I sent over pricing?}"]],
 "subj3":["{final clean|construction cleanup|cleaning bid|post-construction cleaning}",
          "{handover cleaning|site cleanup|final cleaning|cleaning sub}",
          "{cleaning bid|final clean|construction cleanup|cleaning subcontractor}"],
 "s3":[
  ["I'm with Anago of Portland, and we {handle|do} {post-construction cleaning|construction cleanup} for {contractors|builders} {across the metro|around Portland}.","{If you have a project coming up,|If it would be useful,} I {could|can} {walk the site with you|take a look at the space} and {put together accurate pricing|give you an exact price} {for the cleanup|for the final clean}.","{Would that be worth a few minutes this week or next?|Would you be open to a short site visit?|Would that work for you?}"],
  ["{a lot of|many} {contractors|builders} {bring us in|add us} {when their usual cleanup crew is booked|when a handover date moves up}.","{If that ever happens on your projects,|If it would help to have a backup,} {I would be glad to|I can} {send over our details|put together a price for your next job}.","{Would that be useful?|Would you be open to that?}"],
  ["{do you have|is there} {a cleanup crew you rely on|a company you use for final cleans} {right now|at the moment}? {We can schedule|We are able to schedule} {around your handover dates|to fit your timeline}.","{I would be glad to|I can} {walk a site with you|come by for a short visit} and {put together a bid|send over pricing}.","{Would that be helpful?|Would you be open to it?|Would that work?}"]]}

MEDSCH={
 "subj1":["{office cleaning|clinic cleaning|facility cleaning|cleaning quote}",
          "{after-hours cleaning|office cleaning|clinic cleaning|facility cleaning}",
          "{cleaning quote|facility cleaning|office cleaning|janitorial service}",
          "{classroom cleaning|facility cleaning|after-hours cleaning|cleaning quote}",
          "{cleaning schedule|office cleaning|facility cleaning|janitorial service}"],
 "s1":[
  ["{found|came across} "+YOURS+" while {looking into|researching} {practices and schools|healthcare offices and schools} in "+AREA+". I'm with Anago of Portland, and we {handle|take care of} {recurring cleaning|scheduled cleaning} for {medical and dental offices, schools and childcare centers|clinics, practices and learning spaces} {across the metro|around Portland}.",
   "{We work|Our crews work} {after hours|once patients and students have left|outside your operating hours}, {with extra attention on high-touch surfaces|paying close attention to the surfaces people touch most}.",
   CTA1],
  ["I'm with Anago of Portland. We {clean|look after} {medical and dental offices, therapy practices and schools|clinics, practices, schools and childcare centers} {across|around} {the Portland metro|Portland and the surrounding cities}.",
   "{Each account starts with|We start every account with} {an agreed scope for exam rooms, classrooms and common areas|a clear list of what gets cleaned and how often}, {so the standard stays consistent|so nothing gets missed}.",
   CTA1],
  ["who {handles|takes care of} the cleaning for your {office|facility|space} {right now|at the moment}? I'm with Anago of Portland, and we {handle|provide} {recurring cleaning|scheduled cleaning} for {practices, schools and childcare centers|healthcare offices and schools} in "+AREA+".",
   "{If it would be useful to have a second price to compare,|If you would like a number to compare against what you pay now,} {I can put together a quote|I would be glad to send over pricing}.",
   "{Would that help?|Would that be useful?}"],
  ["{in spaces where people come in close contact|in offices and classrooms that see a lot of people}, {the details of cleaning matter more than usual|what gets cleaned, and how often, matters a lot}. I'm with Anago of Portland, and we {handle|take on} {recurring cleaning|scheduled cleaning} for {healthcare offices, schools and childcare centers|practices and learning spaces} {around Portland|across the metro}.",
   CTA1],
  ["{if your current cleaning is|if the cleaning at your space is} {handled by staff after hours|done by your own team at the end of the day}, {we can take that off their plate|that is time we could give back to them}. I'm with Anago of Portland, and we {clean|look after} {practices, schools and childcare centers|healthcare offices and learning spaces} {across the metro|around Portland}.",
   CTA1]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {our crews come in after hours|we work after hours}, so {patients, students and staff are not disrupted|there is no disruption to your day}.","{I would be glad to|I can} {send over pricing|put a quote together} {if it would help|for your space}."],
  ["{a quote only needs|pricing only takes} {a couple of details|a few details}: {roughly how big the space is and how often you want it cleaned|the rough size of the space and how often it needs cleaning}.","{If you send those over, I will get a number back to you quickly.|Send me those and I will have pricing back to you quickly.}"],
  ["{we also handle|we can also take care of} {floors, restrooms and break rooms|restrooms, floors and common areas} {on the same visit|as part of the same schedule}, {so it stays with one company|so you are not managing separate vendors}.",CTA2]],
 "subj3":["{cleaning walkthrough|facility cleaning|cleaning quote|office cleaning}",
          "{cleaning standard|clinic cleaning|facility cleaning|after-hours cleaning}",
          "{cleaning schedule|nightly cleaning|facility cleaning|office cleaning}"],
 "s3":[
  ["I'm with Anago of Portland, and we {clean|look after} {practices, schools and childcare centers|healthcare offices and learning spaces} in "+AREA+".","{If you are open to it,|If it would be useful,} I {could|can} {come by for a short walkthrough|take a quick look at the space} and {put together accurate pricing|give you an exact price} {from there|afterwards}.",WALK],
  ["{a lot of|many} {practices and schools|offices and schools} {come to us|switch to us} {when their current cleaning stops meeting the standard they need|after their last cleaning company became inconsistent}.","{If your current cleaning is not where you want it,|If that sounds familiar,} {I would be glad to|I can} {come by for a short walkthrough|take a quick look} and {send over a quote|put numbers together}.","{Would that be worth a few minutes?|Would you be open to that?}"],
  ["{do you have|is there} a {set|regular} cleaning schedule {in place|for the space} {right now|at the moment}? {We build schedules around|Our schedules are built around} {your operating hours|when your space is empty}, {from nightly to weekly|anywhere from nightly to once a week}.","{I would be glad to|I can} {come by for a short walkthrough|take a quick look} and {put together a quote|send pricing}.","{Would that be helpful?|Would you be open to it?}"]]}

PMRE["s4"]=[("{is there someone else who handles cleaning for your properties?|should I be speaking with someone else about cleaning for your buildings?|would someone else on your team be the right person to talk to about building cleaning?}",RIGHT[1]),
 ("{if a building comes up for a new cleaning vendor|if one of your properties needs a new cleaning vendor} {later this year|down the line|in the coming months}, {I would be glad to put together a quote|I am glad to put pricing together for you}.",LATER[1])]
CONSTR["s4"]=[("{is there someone else who handles cleanup on your projects?|should I be speaking with a project manager about final cleans?|would someone else on your team be the right person to talk to about cleanup?}",RIGHT[1]),
 ("{when your next project gets close to handover|if you have a project coming up} {later this year|in the coming months}, {I would be glad to price the cleanup|I am glad to put together a quote for the final clean}.",LATER[1])]
SEQS={3937369:campaign(COMMERCIAL),3937371:campaign(PMRE),3937372:campaign(CONSTR),3937373:campaign(MEDSCH)}
if __name__=="__main__":
    tot=0
    for cid,seq in SEQS.items():
        errs,g=validate(str(cid),seq); nv=sum(len(s["seq_variants"]) for s in seq); tot+=nv
        print(cid,"steps",len(seq),"variants",nv,"spintax groups",g,"| errors:",len(errs))
        for e in errs[:12]: print("   ",e)
    json.dump({str(k):v for k,v in SEQS.items()},open("anago_seqs.json","w"))
    print("total variants",tot)
