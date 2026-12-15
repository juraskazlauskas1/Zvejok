#!/usr/bin/env python3
"""ZvejOK single-entry legal monitoring pipeline. Does NOT publish legal restrictions."""
import datetime as dt
import difflib
import hashlib
import html
import io
import json
from pathlib import Path
import re
import urllib.request
import zipfile
from xml.etree import ElementTree as ET

BASE='https://e-seimas.lrs.lt/portal/legalAct/lt/TAD/TAIS.441228'
PINNED='https://e-seimas.lrs.lt/rs/actualedition/TAIS.441228/MNDuGCHhds/format/MSO2010_DOCX/'
PINNED_DATE='2026-05-14'
OUT=Path('legal-snapshots');OUT.mkdir(exist_ok=True)
NOW=dt.datetime.now(dt.timezone.utc).isoformat()

def get(url,limit=15000000):
    req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 ZvejOK/1.0'})
    with urllib.request.urlopen(req,timeout=45) as r:
        raw=r.read(limit+1)
    if len(raw)>limit:raise ValueError('Response too large')
    return raw

def official_date():
    page=get(BASE,5000000).decode('utf-8',errors='replace')
    page=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]*>',' ',page)))
    dates=set(re.findall(r'Galiojanti\s+suvestin[eė]\s+redakcija\s*:\s*(\d{4}-\d{2}-\d{2})',page,re.I))
    if len(dates)!=1:raise ValueError('Official current edition date unavailable')
    value=dates.pop();dt.date.fromisoformat(value)
    return value

def docx_text(raw):
    if not raw.startswith(b'PK'):raise ValueError('Not a DOCX file')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        xml=z.read('word/document.xml')
    root=ET.fromstring(xml)
    ns={'w':'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    lines=[]
    for p in root.findall('.//w:p',ns):
        line=''.join((x.text or '') for x in p.findall('.//w:t',ns)).strip()
        if line:lines.append(line)
    text='\n'.join(lines)
    if len(text)<5000 or 'ŽVEJYBOS VIDAUS VANDENYSE TAISYKLĖS' not in text.upper():
        raise ValueError('Official document validation failed')
    return text

def proposals(diff):
    keys={'draudimai':['draudž','žvejyb','neršt','masal'],
          'dydziai_kiekiai':['cm','centimetr','ilgi','kiek','laimik','kilogram'],
          'upiu_ruozai':['upė','ruož','žiot','tilt','užtvank','pried'],
          'isimtys':['išimt','leidžiam','tamsiu','dirbtin']}
    found=[]
    for line in diff.splitlines():
        if not line.startswith(('+','-')) or line.startswith(('+++','---')):continue
        labels=[k for k,words in keys.items() if any(w in line.casefold() for w in words)]
        if labels:found.append({'change':'added' if line[0]=='+' else 'removed','categories':labels,'text':line[1:1201]})
    return found[:1000]

def save_json(name,obj):
    (OUT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

status={'checked_at':NOW,'source':BASE,'archived_edition_from':PINNED_DATE,'publication':'not_performed'}
try:
    current=official_date()
    status['current_edition_from']=current
    if current!=PINNED_DATE:
        status['status']='review_required'
        status['reason']='A different official edition is reported; pinned DOCX is NOT the latest. Fetch and review new edition.'
        save_json('pipeline-status.json',status)
        print(json.dumps(status,ensure_ascii=False))
        raise SystemExit(0)
    text=docx_text(get(PINNED))
    sha=hashlib.sha256(text.encode('utf-8')).hexdigest()
    previous=OUT/'previous-edition.txt'
    old=previous.read_text(encoding='utf-8') if previous.exists() else None
    if old is None: state='first_snapshot'
    elif old==text: state='no_detected_change'
    else: state='review_required'
    status.update(status=state,sha256=sha)
    if state=='review_required':
        diff='\n'.join(difflib.unified_diff(old.splitlines(),text.splitlines(),fromfile='previous',tofile='current',lineterm=''))
        (OUT/'changes.diff').write_text(diff,encoding='utf-8')
        save_json('proposals.json',{'status':'review_required','candidates':proposals(diff),'notice':'Review aid only. No rules-data.json changes.'})
    else:
        (OUT/'changes.diff').unlink(missing_ok=True)
        save_json('proposals.json',{'status':'waiting_for_change','candidates':[]})
    previous.write_text(text,encoding='utf-8')
    save_json('pipeline-status.json',status)
except SystemExit:
    raise
except Exception as exc:
    status.update(status='check_failed',error=str(exc))
    save_json('pipeline-status.json',status)
    print(json.dumps(status,ensure_ascii=False))
    raise SystemExit(1)
print(json.dumps(status,ensure_ascii=False))
