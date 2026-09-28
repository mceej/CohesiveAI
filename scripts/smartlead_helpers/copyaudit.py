import json,re,sys,html
CHECKS={
 "drive-by / fake observation": r"\b(drove (by|past)|driving by|passing by|was in the area|heading back from a job|on my way to a job|saw your|spotted your|noticed your|came across your)\b",
 "ambiguous quote opener": r"(want|need) (a )?(rough |quick )?(commercial cleaning )?quote\??|\bballpark\b|rough numbers",
 "ownership claim": r"\b(I own|I run|owner of|family[- ]owned|owner[- ]operat)",
 "banned preamble": r"(hope (this|you)|just (checking|following up|circling)|circling back|wanted to reach out|touching base|quick question)",
 "if-block inside spintax": r"\{[^{}]*\{\{#if",
}
def flat(s): return html.unescape(re.sub(r"<[^>]+>"," ",s or ""))
for cid in sys.argv[1:]:
    steps=json.load(open(f"seq_{cid}.json"))
    nv=0; hits={}
    for s in steps:
        for v in s.get("sequence_variants") or []:
            if v.get("is_deleted"): continue
            nv+=1
            t=flat((v.get("subject") or "")+" || "+(v.get("email_body") or ""))
            for k,p in CHECKS.items():
                for m in re.finditer(p,t,re.I):
                    hits.setdefault(k,[]).append(f'step{s["seq_number"]}{v.get("variant_label")}: "{t[max(0,m.start()-40):m.end()+40].strip()}"')
    print(f"=== {cid}: {len(steps)} steps, {nv} variants")
    for k,v in hits.items():
        print(f"   {k}: {len(v)}")
        for x in v[:3]: print("      ",x[:170])
