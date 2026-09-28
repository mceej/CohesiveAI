import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=open('sl_key.txt').read().strip()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def get(path):
    for _ in range(4):
        p=subprocess.run(['curl','-s','-A',UA,'--max-time','60',f'https://server.smartlead.ai/api/v1/{path}{"&" if "?" in path else "?"}api_key={K}'],capture_output=True,text=True)
        try: return json.loads(p.stdout)
        except: pass
    return {}
def one(cid):
    c=get(f'campaigns/{cid}'); a=get(f'campaigns/{cid}/analytics'); mb=get(f'campaigns/{cid}/email-accounts')
    mb=mb if isinstance(mb,list) else []
    s=a.get('campaign_lead_stats') or {}
    u=int(a.get('unique_sent_count') or 0); b=int(a.get('bounce_count') or 0)
    return dict(id=cid,name=c.get('name'),status=c.get('status'),leads=s.get('total'),notStarted=s.get('notStarted'),
      inprog=s.get('inprogress'),interested=s.get('interested'),sent=a.get('sent_count'),uniq=u,replies=a.get('reply_count'),
      bounce=b,bpct=round(100*b/u,2) if u else None,maxday=c.get('max_leads_per_day'),gap=c.get('min_time_btwn_emails'),
      followpct=c.get('follow_up_percentage'),sched=c.get('scheduler_cron_value'),
      mbn=len(mb),mbcap=sum(int(m.get('message_per_day') or 0) for m in mb),
      mbdead=sum(1 for m in mb if not m.get('is_smtp_success') or not m.get('is_imap_success')),
      mbids=[m.get('id') for m in mb])
ids=[int(x) for x in sys.argv[2:]]
with ThreadPoolExecutor(6) as ex: rows=list(ex.map(one,ids))
json.dump(rows,open(sys.argv[1],'w'),indent=1)
for r in rows:
    print(f"{r['id']} {r['status']:<9} {str(r['name'])[:62]}")
    print(f"     leads={r['leads']} notStarted={r['notStarted']} inprog={r['inprog']} | sent={r['sent']} uniq={r['uniq']} rep={r['replies']} int={r['interested']} bounce={r['bounce']} ({r['bpct']}%)")
    print(f"     maxLeads/day={r['maxday']} gap={r['gap']}m follow%={r['followpct']} | mailboxes={r['mbn']} cap={r['mbcap']}/day dead={r['mbdead']} | {r['sched']}")
