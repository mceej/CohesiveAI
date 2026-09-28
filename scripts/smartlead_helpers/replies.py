import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=open('sl_key.txt').read().strip()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def get(cid,off):
    for _ in range(4):
        p=subprocess.run(['curl','-s','-A',UA,'--max-time','60',f'https://server.smartlead.ai/api/v1/campaigns/{cid}/statistics?api_key={K}&email_status=replied&offset={off}&limit=100'],capture_output=True,text=True)
        try: return json.loads(p.stdout)
        except: pass
    return {}
def camp(cid):
    first=get(cid,0); tot=int(first.get('total_stats') or 0); rows=list(first.get('data') or [])
    for off in range(100,tot,100): rows+=get(cid,off).get('data') or []
    for r in rows: r['_c']=cid
    return rows
out=[]
with ThreadPoolExecutor(5) as ex:
    for rs in ex.map(camp,[int(x) for x in sys.argv[2:]]): out+=rs
json.dump(out,open(sys.argv[1],'w'))
print("replies pulled:",len(out))
