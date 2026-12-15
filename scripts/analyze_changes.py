#!/usr/bin/env python3
"""Generate review proposals from official text diffs; never infer legal rules automatically."""
import datetime as dt
import json
from pathlib import Path
import re

ROOT=Path('.')
SOURCE=ROOT/'legal-snapshots'/'changes.diff'
CURRENT=ROOT/'rules-data.json'
OUT=ROOT/'legal-review'
OUT.mkdir(exist_ok=True)
if not CURRENT.exists():
    raise SystemExit('Missing rules-data.json in repository root. Check file path.')
if not SOURCE.exists():
    report={'status':'waiting_for_first_change','schema_version':2,'source_diff':str(SOURCE),'candidates':[], 'notice':'No changes.diff exists yet; no legal change analysis performed.'}
    (OUT/'proposals.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (OUT/'review.md').write_text('# ŽvejOK\n\nDar nėra changes.diff. Laukiama tikro oficialaus teksto pasikeitimo.\n',encoding='utf-8')
    print('No changes.diff yet: waiting_for_first_change')
    raise SystemExit(0)
data=json.loads(CURRENT.read_text(encoding='utf-8'))
if data.get('schema_version')!=2: raise SystemExit('Unsupported schema_version')
terms={
 'rules': ['draudž','žvejyb','neršt','masal','lydek','sterk','kiršl','salač','šam','vėgėl','syk','upėtak'],
 'sizes_quantities': ['cm','centimetr','ilgi','dyd','kiek','vienet','kg','kilogram','laimik'],
 'four_two': ['upė','ruož','žiot','tilt','užtvank','pried','neris','nemun','šventoj','minij','dubys'],
 'special': ['išimt','tamsiu','dirbtin','leidžiam','draudžiam','laikotarpi']
}
rows=[]
for line in SOURCE.read_text(encoding='utf-8').splitlines():
    if not line.startswith(('+','-')) or line.startswith(('+++','---')): continue
    body=line[1:].strip()
    if not body:continue
    categories=[name for name,words in terms.items() if any(word in body.casefold() for word in words)]
    if categories:
        rows.append({'change':'added' if line[0]=='+' else 'removed','text':body[:1200], 'categories':categories})
report={'generated_at':dt.datetime.now(dt.timezone.utc).isoformat(),
 'status':'review_required','source_diff':str(SOURCE),'schema_version':2,
 'candidates':rows[:1000], 'truncated':len(rows)>1000,
 'existing_counts':{k:len(data.get(k,[])) for k in ('rules','four','two','special')},
 'notice':'Keyword matching is only a review aid. No legal facts have been verified or automatically applied.'}
(OUT/'proposals.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
md=['# ŽvejOK pakeitimų peržiūra','','Būsena: **reikia žmogaus patikros**. Automatiškai nekeisti `rules-data.json`.','']
for item in report['candidates']:
    md.append(f"- **{item['change']}** ({', '.join(item['categories'])}): {item['text']}")
if not rows: md.append('Atitinkančių raktažodžius pakeitimų nerasta. Tai neįrodo, kad taisyklės nepasikeitė.')
(OUT/'review.md').write_text('\n'.join(md)+'\n',encoding='utf-8')
print(f'Generated {len(report["candidates"])} review candidates')
