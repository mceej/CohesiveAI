import json,subprocess,time
from concurrent.futures import ThreadPoolExecutor
K=open('sl_key.txt').read().strip()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def page(o):
    for a in range(8):
        p=subprocess.run(['curl','-s','-A',UA,'--max-time','70','https://server.smartlead.ai/api/v1/email-accounts/?api_key=%s&offset=%d&limit=100'%(K,o)],capture_output=True,text=True)
        try:
            d=json.loads(p.stdout)
            if isinstance(d,list): return (o,d)
            if 'rate' in p.stdout.lower(): time.sleep(20)
        except: time.sleep(3)
    return (o,None)
seen={}; failed=[]
with ThreadPoolExecutor(max_workers=6) as ex:
    for o,d in ex.map(page,range(0,100000,100)):
        if d is None: failed.append(o); continue
        for a in d: seen[a['id']]=a
json.dump(list(seen.values()),open('mailboxes_all2.json','w'))
print('TOTAL',len(seen),'failed pages',len(failed))
