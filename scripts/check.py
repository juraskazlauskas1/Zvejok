import urllib.request,hashlib,json,datetime,os,re,html
URL='https://e-seimas.lrs.lt/portal/legalAct/lt/TAD/TAIS.441228'
now=datetime.datetime.now(datetime.timezone.utc).isoformat()
try:
 req=urllib.request.Request(URL,headers={'User-Agent':'ZvejOK-rule-monitor/1.0 (GitHub Actions)','Accept':'text/html'})
 with urllib.request.urlopen(req,timeout=35) as response:
  text=response.read(4000000).decode('utf-8','replace')
 if len(text)<1000: raise ValueError('Too short response')
 # Monitor fetched content, not legal meaning. Dynamic page changes can create false positives.
 digest=hashlib.sha256(re.sub(r'\s+',' ',text).encode()).hexdigest()
 old=json.load(open('rules-monitor.json')) if os.path.exists('rules-monitor.json') else {}
 changed=bool(old.get('sha256') and old['sha256']!=digest)
 state={'checked_at':now,'source':URL,'sha256':digest,'status':'review_required' if changed else 'no_detected_change','note':'Stebimas puslapio turinys, ne teisinė redakcija. Taisyklių duomenys automatiškai nekeičiami.'}
 with open('rules-monitor.json','w') as f: json.dump(state,f,ensure_ascii=False,indent=2)
 with open('monitor-change.txt','w') as f: f.write('changed' if changed else 'unchanged')
except Exception as e:
 with open('rules-monitor.json','w') as f: json.dump({'checked_at':now,'source':URL,'status':'check_failed','note':str(e)[:180]},f,ensure_ascii=False,indent=2)
 with open('monitor-change.txt','w') as f: f.write('failed')
