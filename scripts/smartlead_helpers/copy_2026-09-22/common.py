import re,html,json
GREET='{{#if emailType \'==\' "personal"}}{Hi|Hello|Hey|Good {{sl_time_of_day}},} {{first_name}}{{else}}{Hi|Hello|Hey}{{/if}} - '
def P(*paras):
    """paragraph strings -> Smartlead HTML body with blank lines between"""
    out=[]
    for i,p in enumerate(paras):
        if i: out.append("<div><br></div>")
        out.append(f"<div>{p}</div>")
    return "".join(out)
def SIG(company):
    return ("<div><br></div><div>{Best|Best regards|Kind regards},</div><div>%sender-firstname%</div>"
            f"<div><br></div><div>%sender-name%</div><div>{company}</div>")
def body(company,first,*rest):
    return P(GREET+first,*rest)+SIG(company)
def step(n,delay,variants,subject_pools=None):
    vs=[]
    for i,b in enumerate(variants):
        subj=subject_pools[i] if subject_pools else ""
        vs.append({"subject":subj,"email_body":b,"variant_label":chr(65+i)})
    return {"seq_number":n,"seq_delay_details":{"delay_in_days":delay},"seq_variants":vs}

# ---------------- validator ----------------
BANNED=[r"quick question",r"hope this finds",r"hope you",r"following up",r"follow[- ]up",r"circling back",r"one last note",r"last one from me",
        r"closing the loop",r"just checking",r"checking in",r"touching base",r"wanted to reach out",r"no pressure",r"no worries if",
        r"either way",r"if you'?re set",r"if you'?ve got it covered",r"on file",r"drove (by|past)",r"driving by",r"passing by",
        r"in the area (again|today)",r"was in the area",r"on my way to",r"saw your",r"spotted your",r"noticed your",r"I own\b",
        r"family[- ]owned",r"owner[- ]operat",r"\bfounder\b",r"\bballpark\b",r"want a (quick )?quote\?",r"need a quote\?",
        r"stood out",r"caught my eye",r"popped up",r"{{company_name}}",r"—"]
def spintax_groups(s):
    # flat groups only: strip handlebars first
    t=re.sub(r"\{\{[^{}]*\}\}","§",s)
    return t
def validate(label,seq):
    errs=[]; groups=0
    for st in seq:
        for v in st["seq_variants"]:
            tag=f'{label} s{st["seq_number"]}{v["variant_label"]}'
            for fld in ("subject","email_body"):
                s=v[fld]
                t=re.sub(r"\{\{[^{}]*\}\}","§",s)            # mask merge tags / helpers
                # nested spintax?
                depth=0
                for ch in t:
                    if ch=="{": depth+=1
                    elif ch=="}": depth-=1
                    if depth>1 and fld=="email_body" and "§" not in t[:0]: pass
                # detect nesting outside the greeting if-block
                t2=t.replace("§","")
                if re.search(r"\{[^{}]*\{",re.sub(r"<[^>]+>","",t2).replace("{Hi|Hello|Hey|Good ,}","").replace("{Hi|Hello|Hey}","")):
                    errs.append(f"{tag} {fld}: nested spintax")
                # if-block inside spintax
                if re.search(r"\{[^{}|]*\|[^{}]*\{\{#if",s) or re.search(r"\{\{#if[^}]*\}\}[^{}]*\|",re.sub(r"\{\{#if emailType[^}]*\}\}.*?\{\{/if\}\}","",s)):
                    errs.append(f"{tag} {fld}: #if inside spintax")
                # option ending with merge tag
                if re.search(r"\}\}\s*[|}]",s.replace("{{/if}}","").replace("{{else}}","")) and re.search(r"[|{][^{}|]*\{\{\w+\}\}[|}]",s):
                    errs.append(f"{tag} {fld}: spintax option ends with merge tag")
                for b in BANNED:
                    if re.search(b,re.sub(r"<[^>]+>"," ",s),re.I):
                        errs.append(f"{tag} {fld}: banned '{b}'")
            if st["seq_number"] in (1,3):
                opts=re.findall(r"\{([^{}]*)\}",v["subject"])
                if not opts: errs.append(f"{tag}: subject not a spintax pool")
                for o in (opts[0].split("|") if opts else []):
                    if o!=o.lower() or "?" in o or len(o.split())>4: errs.append(f"{tag}: bad subject option '{o}'")
            else:
                if v["subject"]!="": errs.append(f"{tag}: bump must have empty subject")
            groups+=len(re.findall(r"\{[^{}]*\|[^{}]*\}",re.sub(r"\{\{[^{}]*\}\}","",v["email_body"])))
    return errs,groups

def render(s,ex):
    s=re.sub(r"\{\{#if emailType[^}]*\}\}(.*?)\{\{else\}\}.*?\{\{/if\}\}",r"\1",s,flags=re.S)
    while True:
        n=re.sub(r"\{\{#if (\w+)\}\}((?:(?!\{\{#if).)*?)\{\{else\}\}((?:(?!\{\{#if).)*?)\{\{/if\}\}",lambda m:m.group(2) if ex.get(m.group(1)) else m.group(3),s,flags=re.S)
        if n==s: break
        s=n
    for k,v in ex.items(): s=s.replace("{{%s}}"%k,v)
    s=re.sub(r"\{([^{}]*)\}",lambda m:m.group(1).split("|")[0],s)
    s=s.replace("<div><br></div>","\n").replace("</div><div>","\n")
    s=re.sub(r"<[^>]+>","",s); return html.unescape(s).strip()
