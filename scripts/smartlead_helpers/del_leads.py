import json,subprocess,time,os,sys
from concurrent.futures import ThreadPoolExecutor
K=open('sl_key.txt').read().strip()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
LIST=sys.argv[1]; LOG=sys.argv[2]
rows=json.load(open(LIST))
done=set()
if os.path.exists(LOG):
    done={l.split()[0] for l in open(LOG) if l.split()}
def go(o):
    key='%s:%s'%(o['campaign'],o['lead_id'])
    if key in done: return 'skip'
    for a in range(6):
        p=subprocess.run(['curl','-s','-A',UA,'--max-time','60','-X','DELETE',
          'https://server.smartlead.ai/api/v1/campaigns/%s/leads/%s?api_key=%s'%(o['campaign'],o['lead_id'],K)],
          capture_output=True,text=True)
        t=(p.stdout or '').lower()
        if 'success' in t or '"ok":true' in t:
            open(LOG,'a').write('%s ok\n'%key); return 'ok'
        if 'rate limit' in t: time.sleep(25); continue
        time.sleep(3)
    open(LOG,'a').write('%s FAIL\n'%key); return 'fail'
with ThreadPoolExecutor(max_workers=5) as ex:
    res=list(ex.map(go,rows))
import collections
print(collections.Counter(res))
