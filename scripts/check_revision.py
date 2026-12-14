import json, re, urllib.request, datetime, pathlib, sys
from html import unescape
URL='https://e-seimas.lrs.lt/portal/legalAct/lt/TAD/TAIS.441228'
NOW=datetime.datetime.now(datetime.timezone.utc).isoformat()
state_path=pathlib.Path('revision-status.json')
old=json.loads(state_path.read_text(encoding='utf-8')) if state_path.exists() else {}
result={'checked_at':NOW,'source':URL,'status':'check_failed','revision':None,'previous_revision':old.get('revision'),'note':'Ši patikra nekeičia žvejybos ribojimų.'}
try:
 req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0 (compatible; ZvejOK revision watcher)','Accept-Language':'lt'})
 with urllib.request.urlopen(req,timeout=35) as r:
  page=unescape(r.read(4000000).decode('utf-8','replace'))
 # Deliberately fail closed if site changes format. Do not infer revision from a random date.
 m=re.search(r'Galiojanti\s+suvestin(?:ė|e)\s+redakcija\s*:?\s*(20\d\d[-.]\d\d[-.]\d\d)',page,re.I)
 if not m: raise ValueError('Nepavyko patikimai aptikti galiojančios redakcijos datos')
 rev=m.group(1).replace('.','-')
 datetime.date.fromisoformat(rev)
 result['revision']=rev
 result['status']='review_required' if old.get('revision') and old['revision']!=rev else 'no_detected_change'
except Exception as exc:
 result['error']=str(exc)[:220]
state_path.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
# Nonzero on failure so workflow cannot appear green on failed retrieval.
if result['status']=='check_failed':sys.exit(1)
