import json, pathlib, datetime, hashlib
status=json.loads(pathlib.Path('revision-status.json').read_text(encoding='utf-8'))
rules=json.loads(pathlib.Path('rules-data.json').read_text(encoding='utf-8'))
revision=status.get('revision')
if status.get('status')=='check_failed' or not revision:
 result={'status':'source_unavailable','source_revision':revision,'data_revision':rules.get('verified_revision'),'review_required':True}
elif rules.get('status')!='verified' or rules.get('verified_revision')!=revision:
 result={'status':'review_required','source_revision':revision,'data_revision':rules.get('verified_revision'),'review_required':True}
else:
 result={'status':'matched','source_revision':revision,'data_revision':rules.get('verified_revision'),'review_required':False}
result['checked_at']=datetime.datetime.now(datetime.timezone.utc).isoformat()
result['warning']='Ši patikra nereiškia, kad taisyklių turinys teisiškai patvirtintas.'
pathlib.Path('rules-review-status.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
