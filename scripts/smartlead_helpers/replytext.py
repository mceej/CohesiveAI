import json,subprocess,sys,re,html
from concurrent.futures import ThreadPoolExecutor
K=open('sl_key.txt').read().strip()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def get(url):
    for _ in range(4):
        p=subprocess.run(['curl','-s','-A',UA,'--max-time','60',url],capture_output=True,text=True)
        try: return json.loads(p.stdout)
        except: pass
    return {}
def clean(s):
    s=re.sub(r"<br\s*/?>|</p>|</div>","\n",s or ""); s=re.sub(r"<[^>]+>","",s); s=html.unescape(s)
    s=re.split(r"\n\s*On .{5,80}wrote:|\n-{2,}\s*Original Message|\nFrom: ",s)[0]
    return re.sub(r"\s+"," ",s).strip()
def one(r):
    lead=get(f"https://server.smartlead.ai/api/v1/leads/?api_key={K}&email={r['lead_email']}")
    lid=lead.get("id")
    if not lid: return {**r,"reply":"(lead not found)"}
    mh=get(f"https://server.smartlead.ai/api/v1/campaigns/{r['_c']}/leads/{lid}/message-history?api_key={K}")
    hist=mh.get("history") if isinstance(mh,dict) else mh
    reps=[m for m in (hist or []) if (m.get("type") or "").upper()=="REPLY"]
    txt=" || ".join(clean(m.get("email_body")) for m in reps)[:600]
    return {**r,"lead_id":lid,"company":lead.get("company_name"),"reply":txt or "(no reply body)"}
rs=json.load(open(sys.argv[1])); cut=sys.argv[3] if len(sys.argv)>3 else ""
seen={}
for r in sorted(rs,key=lambda x:x.get("reply_time") or ""): seen.setdefault((r["_c"],r["lead_email"]),r)
todo=[r for r in seen.values() if not r.get("lead_category") and (r.get("reply_time") or "")>=cut]
with ThreadPoolExecutor(5) as ex: out=list(ex.map(one,todo))
json.dump(out,open(sys.argv[2],"w"),indent=1)
for o in out: print(f'[{o["_c"]}] {o["reply_time"][:10]} {o["lead_email"]} | {str(o.get("company"))[:30]}\n      >> {o["reply"][:330]}')
