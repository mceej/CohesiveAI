from common import *
CO="True North Craftsmen"
AREA="{{#if informalAddress}}{{informalAddress}}{{else}}Hamilton County{{/if}}"
YOURS="your {{#if informalIndustry}}{{informalIndustry}}{{else}}office{{/if}}"
COVER_CO="{serving Hamilton County|working across Hamilton County|serving Carmel, Fishers, Westfield and nearby towns}"
COVER="{across Hamilton County|around Carmel, Fishers and Westfield|in Carmel, Fishers, Westfield and the surrounding towns}"
CTAQ="{Would it help if I put together a quote?|I would be glad to put together a quote. Would that be useful?|If it would help, I can put together pricing. Would you like me to?}"
LATERP=("{if a painting project comes up|if you have painting planned} {later this year|in the coming months|down the line}, {I would be glad to put together a quote|I am glad to put pricing together for you}.",
        "{You can reply to this email any time and I will get it started.|A reply to this email any time is all it takes, and I will put it together.}")
def campaign(a):
    return [step(1,1,[body(CO,*v) for v in a["s1"]],a["subj1"]),step(2,4,[body(CO,*v) for v in a["s2"]]),
            step(3,7,[body(CO,*v) for v in a["s3"]],a["subj3"]),step(4,5,[body(CO,*v) for v in a["s4"]])]

AGENTS={
 "subj1":["{listing paint prep|pre-listing painting|painting before listing|paint for listings}",
          "{listing touch-ups|pre-listing painting|listing paint prep|interior repaint}",
          "{painter for sellers|listing painting|pre-listing paint|paint touch-ups}",
          "{pre-listing painting|paint for listings|listing refresh|interior repaint}",
          "{listing paint prep|painter for listings|pre-listing painting|seller painting}"],
 "s1":[
  ["I'm with True North Craftsmen, a painting company "+COVER_CO+". We {help|work with} {real estate agents|agents} {get homes ready to list|prepare homes before they go on the market} with {interior and exterior painting|fresh paint inside and out}.",
   "{A clean, neutral repaint|Fresh paint in the main rooms} {helps a home show better in photos and at showings|makes a big difference in listing photos}, and {it is usually the seller who pays for it|the work is normally paid for by the seller}.",
   "{Would it help to have a painter you can send sellers to?|Would it be useful to have a painter lined up for your next listing?|Would it help to keep our details for your next listing?}"],
  ["{when|if} a {seller|listing} needs {paint work|a repaint|touch-ups} before {photos|it goes live}, who do you {usually call|normally send them to}? I'm with True North Craftsmen, and we {do|handle} {pre-listing painting|interior and exterior painting} "+COVER+".",
   "We {work around listing timelines|plan our schedule around listing dates} and {take care of|handle} {walls, trim and doors|interior rooms and trim} {so the home is ready for photos|before the photographer arrives}.",
   "{Would it help to have us as another option?|Would it be useful to keep our number for your next listing?}"],
  ["do your sellers ever ask {who to call for painting|for a painter} before {they list|listing}? I'm with True North Craftsmen, and we {do|handle} {pre-listing painting|interior and exterior repaints} "+COVER+".",
   "{I would be glad to send over how we usually work with agents|I can send over a short note on how we work with agents and sellers}.",
   "{Would that be useful?|Would that help?}"],
  ["I'm with True North Craftsmen. We {paint|repaint} homes {before they go on the market|ahead of listing} "+COVER+", {inside and out|interior and exterior}.",
   "{We can walk the home with the seller|We are glad to meet the seller at the home}, {put together a price|give them a quote}, and {schedule the work around the listing date|fit the work in before photos}, so {there is one less thing for you to coordinate|you are not stuck chasing a painter}.",
   "{Would it help to have us on your list for sellers?|Would it be useful to have us as a painter you can refer?}"],
  ["{paint is|a fresh coat of paint is} {one of the simplest ways|one of the easier ways} to {help a home show well|get a home ready for the market}, {and sellers often ask their agent who to use|and it is a question sellers often bring to their agent}. I'm with True North Craftsmen, and we {handle|do} {pre-listing painting|interior and exterior painting} "+COVER+".",
   "{Would it help to have a painter you can point them to?|Would it be useful to have us as a referral for your sellers?}"]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {we can usually start with a walkthrough and a written quote for the seller|we give sellers a written quote after a short walkthrough}, so {they know the cost before anything is booked|there are no surprises on price}.","{Would it help to have us as an option?|Would that be useful for your sellers?}"],
  ["{if you have a listing coming up|if a seller is getting ready to list} {in the next few weeks|soon}, {I would be glad to|I can} {meet the seller at the home|take a look at the house with the seller} and {put together a quote|give them a price}.","{Would that be useful?|Would that help?}"],
  ["{we also handle|we can also take care of} {exterior touch-ups, trim and front doors|doors, trim and exterior touch-ups}, {which buyers notice from the curb|which make a difference in listing photos}.","{Would it help to have our details for your next listing?|Would that be useful to have on hand?}"]],
 "subj3":["{listing painting|seller painting|pre-listing paint|painter for listings}",
          "{paint before photos|listing touch-ups|pre-listing painting|interior repaint}",
          "{painting referral|listing paint prep|pre-listing painting|seller painting}"],
 "s3":[
  ["I'm with True North Craftsmen, and we {do|handle} {pre-listing painting|interior and exterior painting} "+COVER+".","{If you have a seller getting ready to list,|If a listing of yours could use paint,} {I would be glad to|I can} {walk the home with them|take a look at the house} and {put together a quote|give them a price}.","{Would that be worth passing along?|Would that help with your next listing?}"],
  ["{a lot of|many} {agents|real estate agents} {keep a painter on their list|have a painter they send sellers to} {for exactly this|for listing prep}.","{If you do not have one you rely on yet,|If it would help to have another option,} {I would be glad to be that painter|we would be glad to be that option}.","{Would it help to talk for a few minutes this week?|Would a short call this week be useful?}"],
  ["{how do you usually handle|what do you usually do about} {paint touch-ups before a listing|homes that need paint before listing}? {We can turn a home around|We work} {on listing timelines|to fit the listing date}.","{I would be glad to|I can} {meet you or the seller at the next one|take a look at the next home that needs it} and {put together a quote|give a price}.","{Would that be helpful?|Would that work for you?}"]],
 "s4":[
  ("{is there someone at your office who keeps the vendor list for sellers?|should I be speaking with someone else at your brokerage about painting referrals?|would someone else on your team be the right person to talk to about painting referrals?}","{If so, I would be grateful for a name.|If so, I would appreciate being pointed in the right direction.}"),
  ("{if a seller needs paint before listing|if you have a listing that needs paint} {later this year|in the coming months|down the line}, {I would be glad to put together a quote|I am glad to give them a price}.",LATERP[1])]}

PMS={
 "subj1":["{turnover painting|unit repaints|painting vendor|property painting}",
          "{painting vendor|turnover painting|common area painting|exterior painting}",
          "{exterior painting|painting before winter|property painting|exterior repaint}",
          "{painting quote|unit repaints|turnover painting|painting vendor}",
          "{property painting|painting vendor|repaint pricing|turnover painting}"],
 "s1":[
  ["I'm with True North Craftsmen, a painting company "+COVER_CO+". We {handle|take care of} {turnover repaints|repaints between tenants}, {common areas|hallways and common areas} and {exterior work|exteriors} for {property managers|management companies}.",
   "We {schedule around move-out dates|work to your turnover dates} {so units are ready for the next tenant|so a unit is not sitting empty longer than it needs to}.",
   "{Would it help to have another painter you can call on?|Would it be useful to add us to your vendor list?|Would it help to have us as a painting option?}"],
  ["who do you {usually call|normally use} for {turnover painting|repaints between tenants} {right now|at the moment}? I'm with True North Craftsmen, and we {do|handle} {interior and exterior painting|repaints and common area work} "+COVER+".",
   "{If it would help to have a second option,|If you would like a backup painter,} {I would be glad to send over our details|I can send over pricing for a typical unit}.",
   "{Would that be useful?|Would that help?}"],
  ["{with the weather turning|as the season changes}, {there is usually a short window left for exterior painting|exterior paint work gets harder to schedule}. I'm with True North Craftsmen, and we {handle|do} {exterior repaints|exterior painting and trim} for {property managers|management companies} "+COVER+".",
   "{If any of your properties need exterior work before winter,|If you have exterior work you would like done before the cold sets in,} {I would be glad to put together a quote|I can put a quote together}.",
   "{Would that be useful?|Would that help?}"],
  ["I'm with True North Craftsmen. We {work with|paint for} {property managers|management companies} "+COVER+" on {turnovers, common areas and exteriors|unit repaints, hallways and exterior work}.",
   "{We can price a typical unit up front|We can give you a standard price for a typical unit}, {so each turnover is quick to approve|so you are not waiting on a new quote every time}.",
   "{Would that be useful?|Would it help if I sent over pricing for a typical unit?}"],
  ["{is painting something you handle|do you manage painting} {in-house|with your own maintenance team}, or {do you bring in a vendor|do you use an outside painter}? I'm with True North Craftsmen, and we {do|handle} {turnover and common area painting|interior and exterior painting} "+COVER+".",
   "{If you use outside painters,|If an outside painter would help,} {I would be glad to send over our details|I can send over pricing}.",
   "{Would that help?|Would that be useful?}"]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {we can start with a single unit|we are glad to start with one turnover} {so you can see the work before committing to more|before anything longer term}.","{Would it help if I sent over pricing?|Should I put a quote together for a typical unit?}"],
  ["{a quote only needs|pricing only takes} {a few details|a couple of details}: {the unit size and what needs painting|roughly how many rooms and whether trim and doors are included}.","{If you send those over, I will get a number back to you quickly.|Send me those and I will have pricing back to you quickly.}"],
  ["{we also handle|we can also take care of} {hallways, stairwells and exterior trim|common areas and exterior touch-ups}, {so it stays with one painting vendor|so you are not managing several painters}.","{Would a quote be useful?|Should I put pricing together for you?}"]],
 "subj3":["{painting walkthrough|property painting|repaint quote|exterior painting}",
          "{painting vendor|turnover painting|unit repaints|common area painting}",
          "{painting schedule|turnover painting|property painting|repaint pricing}"],
 "s3":[
  ["I'm with True North Craftsmen, and we {paint for|work with} {property managers|management companies} "+COVER+".","{If you are open to it,|If it would be useful,} I {could|can} {walk one of your properties|take a look at a unit or common area} and {put together accurate pricing|give you an exact price}.","{Would sometime this week or next work?|Would you be open to a short visit in the next week or two?}"],
  ["{a lot of|many} {property managers|management companies} {bring us in|add us} {when their usual painter is booked out|when turnovers start stacking up}.","{If that happens on your properties,|If it would help to have a backup,} {I would be glad to|I can} {send over our details|put together a price for your next turnover}.","{Would that be useful?|Would you be open to that?}"],
  ["{do you have|is there} {a painter you rely on for turnovers|a painting vendor you use} {right now|at the moment}? {We plan around|We schedule to} {move-out dates|your turnover dates}.","{I would be glad to|I can} {walk a unit with you|come by for a short visit} and {put together a quote|send pricing}.","{Would that be helpful?|Would that work?}"]],
 "s4":[
  ("{is there someone else who handles painting for your properties?|should I be speaking with someone else about painting vendors?|would someone else on your team be the right person to talk to about painting?}","{If so, I would be grateful for a name.|If so, I would appreciate being pointed in the right direction.}"),
  ("{if a turnover or exterior project comes up|if you have painting planned} {later this year|in the coming months}, {I would be glad to put together a quote|I am glad to put pricing together for you}.",LATERP[1])]}

BUILDERS={
 "subj1":["{painting sub|painting subcontractor|paint crew|new build painting}",
          "{finish painting|painting sub|interior painting|paint crew}",
          "{painting bid|painting subcontractor|new build painting|finish painting}",
          "{paint crew|painting sub|remodel painting|painting bid}",
          "{painting subcontractor|paint crew|new construction painting|painting sub}"],
 "s1":[
  ["{found|came across} your company while {looking into|researching} {builders|contractors} in "+AREA+". I'm with True North Craftsmen, and we {work with|paint for} {general contractors and custom builders|builders and general contractors} on {new builds and remodels|new construction and remodel projects}.",
   "We {plan around your build schedule|work to your schedule} and {clean up before the next trade comes in|leave the site ready for the next trade}.",
   "{Would it help to have another painting sub you can call on?|Would it be useful to add us as a painting subcontractor?|Would it help to have us bid your next project?}"],
  ["I'm with True North Craftsmen, a painting company "+COVER_CO+". We {handle|do} {interior and exterior painting|interior, exterior and trim painting} for {builders and general contractors|custom builders and contractors} on {new builds and remodels|new construction and renovations}.",
   "{Would it help to have us price your next project?|Would it be useful to get a painting bid on your next job?}"],
  ["how far out is your painting sub {booked|scheduling} {right now|this season}? I'm with True North Craftsmen, and we {paint for|work with} {builders and contractors|general contractors and custom builders} "+COVER+".",
   "{If it would help to have another crew,|If you would like a second option,} {I would be glad to bid your next project|I can price out your next job}.",
   "{Would that be useful?|Would that help?}"],
  ["{if you have plans for an upcoming project|if you have a set of plans for your next build}, {I would be glad to put together a painting bid from them|we can put together a painting bid from the drawings}. I'm with True North Craftsmen, and we {paint for|work with} {builders and contractors|general contractors and custom builders} "+COVER+".",
   "{Would that be useful?|Would that help?|Should I take a look?}"],
  ["{near the end of a build|at the finish stage of a project}, {painting is usually one of the trades that sets the handover date|the painting schedule often decides when a project can be handed over}. I'm with True North Craftsmen, and we {work with|paint for} {builders and general contractors|custom builders and contractors} "+COVER+".",
   "{Would it help to have us lined up for your next project?|Would it be useful to get a painting bid on your next job?}"]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {we also handle trim, doors and touch-ups at the punch list stage|we stay on through punch list touch-ups}, so {there is nothing left for your team at the end|the finish stays clean through handover}.","{Would it help to have us bid your next project?|Should I put a price together for an upcoming job?}"],
  ["{a bid only needs|pricing only takes} {a few details|a couple of details}: {the plans or square footage and your expected paint start date|square footage, the scope and when you expect to be ready for paint}.","{If you send those over, I will get a number back to you quickly.|Send me those and I will have a bid back to you quickly.}"],
  ["{we can work|we are glad to work} {one project at a time|on a single job first} {so you can see our work before anything bigger|before you commit to more}.","{Would a bid on your next project be useful?|Would that help?}"]],
 "subj3":["{painting bid|painting sub|finish painting|paint crew}",
          "{painting subcontractor|remodel painting|new build painting|paint crew}",
          "{painting schedule|painting bid|painting sub|finish painting}"],
 "s3":[
  ["I'm with True North Craftsmen, and we {paint for|work with} {builders and contractors|general contractors and custom builders} "+COVER+".","{If you have a project coming up,|If it would be useful,} I {could|can} {walk the site with you|take a look at the plans} and {put together an accurate bid|give you an exact price}.","{Would that be worth a few minutes this week or next?|Would you be open to a short site visit?}"],
  ["{a lot of|many} {builders|contractors} {bring us in|add us} {when their usual painter is booked out|when a schedule moves up}.","{If that ever happens on your projects,|If it would help to have a backup,} {I would be glad to|I can} {send over our details|bid your next job}.","{Would that be useful?|Would you be open to that?}"],
  ["{do you have|is there} {a painting sub you rely on|a paint crew you use} {right now|at the moment}? {We plan around|We schedule to} {your build dates|your timeline}.","{I would be glad to|I can} {look over your next set of plans|walk a site with you} and {put together a bid|send pricing}.","{Would that be helpful?|Would that work?}"]],
 "s4":[
  ("{is there someone else who handles subcontractor bids on your projects?|should I be speaking with a project manager about painting?|would someone else on your team be the right person to talk to about painting subs?}","{If so, I would be grateful for a name.|If so, I would appreciate being pointed in the right direction.}"),
  ("{when your next project gets to the painting stage|if you have a project coming up} {later this year|in the coming months}, {I would be glad to put together a bid|I am glad to price it for you}.",LATERP[1])]}

HEALTH={
 "subj1":["{office painting|facility painting|clinic repaint|painting quote}",
          "{after-hours painting|office repaint|facility painting|painting quote}",
          "{facility painting|office painting|interior repaint|painting quote}",
          "{painting quote|office repaint|after-hours painting|clinic painting}",
          "{interior painting|facility painting|office painting|painting quote}"],
 "s1":[
  ["{found|came across} "+YOURS+" while {looking into|researching} {healthcare offices|practices and care facilities} in "+AREA+". I'm with True North Craftsmen, and we {paint|repaint} {dental offices, clinics and care facilities|medical offices and care facilities} "+COVER+".",
   "We {work in the evenings or on weekends|schedule work after hours or on weekends} {so patients and staff are not disrupted|so there is no disruption to patient care}, and {can use low-odor paint|can use low-odor products} {for spaces that stay in use|in areas that stay occupied}.",
   CTAQ],
  ["I'm with True North Craftsmen, a painting company "+COVER_CO+". We {handle|do} {interior painting|repaints} for {dental offices, medical practices and nursing homes|clinics, practices and care facilities}.",
   "{We plan the work around your hours|We work around your schedule}, {one area at a time if needed|in sections if the space needs to stay open}, {so your office keeps running|so patients are not affected}.",
   CTAQ],
  ["how long has it been since your {office|facility} {was last repainted|had a fresh coat of paint}? I'm with True North Craftsmen, and we {repaint|paint} {healthcare offices and care facilities|dental offices, clinics and nursing homes} "+COVER+".",
   "{We work after hours or on weekends|We schedule around your hours}, {so there is no disruption to your day|so patients and staff are not affected}.",
   CTAQ],
  ["{hallways, waiting rooms and exam rooms|high-traffic areas in medical offices} {tend to need repainting more often than other spaces|see a lot of wear from daily use}. I'm with True North Craftsmen, and we {handle|do} {interior repaints|interior painting} for {practices and care facilities|healthcare offices and nursing homes} "+COVER+".",
   CTAQ],
  ["{is repainting something on your list for this year|do you have any painting planned for your space} {or next year|in the coming months}? I'm with True North Craftsmen, and we {paint|repaint} {medical and dental offices and care facilities|clinics, practices and nursing homes} "+COVER+", {working after hours|working evenings and weekends}.",
   "{If it would help to have a number for planning,|If it would be useful to have pricing ahead of time,} {I can put together a quote|I would be glad to send over pricing}.",
   "{Would that be useful?|Would that help?}"]],
 "s2":[
  ["{one thing I should have mentioned|I should have mentioned}: {we can work in sections|we can paint one area at a time}, so {the rest of your space stays open|you do not have to close}.","{Would it help if I put together a quote?|Should I put pricing together for you?}"],
  ["{a quote only needs|pricing only takes} {a few details|a couple of details}: {which rooms or areas you have in mind and a rough size|the areas you would like painted and roughly how big they are}.","{If you send those over, I will get a number back to you quickly.|Send me those and I will have pricing back to you quickly.}"],
  ["{we also handle|we can also take care of} {doors, trim and touch-ups|trim, doors and exterior touch-ups} {on the same visit|as part of the same job}, {so it stays with one company|so you are not managing several painters}.","{Would a quote be useful?|Should I put pricing together for you?}"]],
 "subj3":["{painting walkthrough|facility painting|repaint quote|office painting}",
          "{after-hours painting|office repaint|facility painting|interior painting}",
          "{painting schedule|office painting|facility repaint|painting quote}"],
 "s3":[
  ["I'm with True North Craftsmen, and we {paint|repaint} {healthcare offices and care facilities|practices, clinics and nursing homes} "+COVER+".","{If you are open to it,|If it would be useful,} I {could|can} {come by for a short walkthrough|take a quick look at the space} and {put together accurate pricing|give you an exact price}.","{Would sometime this week or next work?|Would you be open to a short visit in the next week or two?}"],
  ["{a lot of|many} {practices|healthcare offices} {put off repainting|delay repainting} {because they cannot close|because of the disruption}. {We work after hours and in sections|We paint after hours and one area at a time}, {so that is not an issue|so the office can stay open}.","{I would be glad to|I can} {come by for a short walkthrough|take a quick look} and {send over a quote|put numbers together}.","{Would that be worth a few minutes?|Would you be open to that?}"],
  ["{do you have|is there} {a painter you rely on for your facility|a painting company you use} {right now|at the moment}? {We plan around|We schedule to} {your hours|when your space is empty}.","{I would be glad to|I can} {come by for a short visit|take a quick look} and {put together a quote|send pricing}.","{Would that be helpful?|Would that work?}"]],
 "s4":[
  ("{is there someone else who handles facility projects like painting?|should I be speaking with an office or facilities manager about painting?|would someone else on your team be the right person to talk to about painting?}","{If so, I would be grateful for a name.|If so, I would appreciate being pointed in the right direction.}"),
  LATERP]}

AUDS={"Real Estate Agents (Pre-Listing Painting)":AGENTS,"Property Managers":PMS,
      "General Contractors & Custom Builders":BUILDERS,"Healthcare, Dental & Nursing Homes":HEALTH}
if __name__=="__main__":
    out={}
    for name,a in AUDS.items():
        seq=campaign(a); errs,g=validate(name,seq); nv=sum(len(s["seq_variants"]) for s in seq)
        print(f"{name}: steps {len(seq)} variants {nv} spintax groups {g} | errors {len(errs)}")
        for e in errs[:10]: print("   ",e)
        out[name]=seq
    json.dump(out,open("truenorth_seqs.json","w"))
