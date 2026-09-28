import json,subprocess,sys
K=open('sl_key.txt').read().strip()
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
def curl(args): return subprocess.run(["curl","-sS","-A",UA]+args,capture_output=True,text=True).stdout
def get_seq(cid): return json.loads(curl([f"https://server.smartlead.ai/api/v1/campaigns/{cid}/sequences?api_key={K}"]))
def push(cid,new):
    old={s["seq_number"]:s for s in get_seq(cid)}
    payload=[]
    for st in new:
        n=st["seq_number"]; o=old.get(n)
        ovars=[v for v in (o or {}).get("sequence_variants") or [] if not v.get("is_deleted")]
        vs=[]
        for i,nv in enumerate(st["seq_variants"]):
            d=dict(nv)
            if i<len(ovars): d["id"]=ovars[i]["id"]
            vs.append(d)
        for ov in ovars[len(st["seq_variants"]):]:
            vs.append({"id":ov["id"],"subject":ov.get("subject") or "","email_body":ov.get("email_body") or "","variant_label":ov.get("variant_label"),"is_deleted":True})
        step={"seq_number":n,"seq_delay_details":st["seq_delay_details"],"seq_variants":vs}
        if o: step["id"]=o["id"]
        payload.append(step)
    extra=[n for n in old if n>len(new)]
    r=curl(["-X","POST",f"https://server.smartlead.ai/api/v1/campaigns/{cid}/sequences?api_key={K}","-H","Content-Type: application/json","-d",json.dumps({"sequences":payload})])
    return r,extra
def verify(cid,new):
    live=get_seq(cid); ok=True; lines=[]
    for st in new:
        L=[s for s in live if s["seq_number"]==st["seq_number"]]
        if not L: lines.append(f"  step {st['seq_number']}: MISSING"); ok=False; continue
        act=[v for v in L[0].get("sequence_variants") or [] if not v.get("is_deleted")]
        want=[(v["subject"],v["email_body"]) for v in st["seq_variants"]]
        got=[(v.get("subject") or "",v.get("email_body") or "") for v in act]
        match=sorted(want)==sorted(got)
        ok&=match
        lines.append(f"  step {st['seq_number']}: live active variants {len(act)} / expected {len(want)} | content match {match} | delay {L[0].get('seq_delay_details')}")
    lines.append(f"  total steps live: {len(live)}")
    return ok,lines
if __name__=="__main__":
    src,cid=sys.argv[1],sys.argv[2]
    seqs=json.load(open(src)); new=seqs[cid]
    r,extra=push(int(cid),new)
    print(cid,"POST ->",r[:220],"| extra old steps:",extra)
    ok,lines=verify(int(cid),new); print("VERIFIED" if ok else "MISMATCH"); print("\n".join(lines))
