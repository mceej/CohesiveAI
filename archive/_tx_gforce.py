import sys,json,re
SRC,OUT,COMPANY,SCRUB=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
arr=json.load(open(SRC))
def body(t):
    t=(t or '').replace('%sender-firstname%','%sender-firstname%<br>'+COMPANY)
    if SCRUB=='yes':
        t=re.sub(r'(?i)paving and sealcoating','sealcoating',t); t=re.sub(r'(?i)sealcoating and paving','sealcoating',t); t=re.sub(r'(?i)paving','sealcoating',t)
    return t
def subj(t):
    t=t or ''
    if SCRUB=='yes': t=re.sub(r'(?i)paving','sealcoating',t)
    return t
seqs=[]
for s in sorted(arr,key=lambda x:x.get('seq_number',0)):
    d=(s.get('seq_delay_details') or {}).get('delayInDays',1)
    seqs.append({"seq_number":s["seq_number"],"seq_delay_details":{"delay_in_days":d},"seq_variants":[{"subject":subj(v.get("subject")),"email_body":body(v.get("email_body")),"variant_label":v.get("variant_label")} for v in (s.get('sequence_variants') or [])]})
json.dump({"sequences":seqs},open(OUT,'w'))
