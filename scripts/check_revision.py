import datetime, json, pathlib, re, sys, urllib.request
from html import unescape
from html.parser import HTMLParser
URL='https://e-seimas.lrs.lt/portal/legalAct/lt/TAD/TAIS.441228'
STATE=pathlib.Path('revision-status.json')
class Text(HTMLParser):
 def __init__(self): super().__init__();self.parts=[]
 def handle_data(self,data): self.parts.append(data)
def extract_revision(page):
 p=Text();p.feed(page)
 visible=' '.join(p.parts)
 candidates=[visible,unescape(page),unescape(page.replace('\\u0117','ė'))]
 for text in candidates:
  text=re.sub(r'\s+',' ',text)
  for pattern in [r'Galiojanti\s+suvestin\w*\s+redakcija\s*:?\s*(?:nuo\s*)?(20\d{2}[-./]\d{1,2}[-./]\d{1,2})',r'Suvestin\w*\s+redakcija\s+nuo\s+(20\d{2}[-./]\d{1,2}[-./]\d{1,2})']:
   m=re.search(pattern,text,re.I)
   if m:
    parts=re.split('[-./]',m.group(1));date='-'.join([parts[0],parts[1].zfill(2),parts[2].zfill(2)])
    datetime.date.fromisoformat(date)
    return date
 raise ValueError('Šaltinyje nerasta aiškiai nurodyta galiojanti suvestinė redakcija; galimas dinaminis turinys')
def main():
 old=json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else {}
 result={'checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'source':URL,'revision':None,'previous_revision':old.get('revision'),'status':'check_failed'}
 try:
  req=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0','Accept-Language':'lt-LT,lt;q=0.9'})
  with urllib.request.urlopen(req,timeout=35) as response:page=response.read(4000000).decode('utf-8','replace')
  revision=extract_revision(page)
  result['revision']=revision
  result['status']='review_required' if old.get('revision') and old['revision']!=revision else 'no_detected_change'
 except Exception as e:result['error']=str(e)[:250]
 STATE.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(result,ensure_ascii=False))
 if result['status']=='check_failed':sys.exit(1)
if __name__=='__main__':main()
