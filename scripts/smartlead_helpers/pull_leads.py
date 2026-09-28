import json,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
K=open('sl_key.txt').read().strip()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def page(a):
    cid,off=a
    for _ in range(6):
        p=subprocess.run(['curl','-s','-A',UA,'--max-time','70',
          'https://server.smartlead.ai/api/v1/campaigns/%d/leads?api_key=%s&offset=%d&limit=100'%(cid,K,off)],
          capture_output=True,text=True)
        try:
            d=json.loads(p.stdout)
            if isinstance(d,dict) and 'data' in d: return d
        except: pass
    return {'data':[],'total_leads':0}
out_name=sys.argv[1]; CAMPS=[int(x) for x in sys.argv[2:]]
rows=[]
for cid in CAMPS:
    first=page((cid,0)); tot=int(first.get('total_leads') or 0)
    r=list(first.get('data') or [])
    offs=[(cid,o) for o in range(100,tot+100,100)]
    if offs:
        with ThreadPoolExecutor(max_workers=4) as ex:
            for x in ex.map(page,offs): r+=(x.get('data') or [])
    for z in r: z['_campaign']=cid
    print(cid,'->',len(r),'/',tot,flush=True)
    rows+=r
json.dump(rows,open(out_name,'w'))
print('TOTAL',len(rows))
