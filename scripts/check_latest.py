#!/usr/bin/env python3
"""Check official D1-14 current edition date, fail closed when parsing is uncertain."""
import datetime as dt
import html
import json
import re
import urllib.request
from pathlib import Path

URL = 'https://e-seimas.lrs.lt/portal/legalAct/lt/TAD/TAIS.441228'
BASELINE = '2026-05-14'  # Pinned DOCX edition currently archived
OUT = Path('legal-snapshots')
OUT.mkdir(exist_ok=True)
req = urllib.request.Request(URL, headers={'User-Agent':'Mozilla/5.0 ZvejOK-monitor/1.0'})
result = {'checked_at':dt.datetime.now(dt.timezone.utc).isoformat(), 'source':URL, 'archived_edition_from':BASELINE}
try:
    with urllib.request.urlopen(req, timeout=40) as response:
        raw = response.read(5_000_001)
    if len(raw)>5_000_000: raise ValueError('Response too large')
    page = html.unescape(re.sub(r'<[^>]+>', ' ', raw.decode('utf-8', errors='replace')))
    page = re.sub(r'\s+', ' ', page)
    dates = re.findall(r'Galiojanti\s+suvestin[eė]\s+redakcija\s*:\s*(\d{4}-\d{2}-\d{2})', page, re.I)
    if len(set(dates)) != 1: raise ValueError('Could not unambiguously read current edition date')
    current = dates[0]
    dt.date.fromisoformat(current)
    result['current_edition_from'] = current
    result['status'] = 'review_required' if current != BASELINE else 'no_new_edition_detected'
    result['note'] = 'Date comparison only; newer edition text must be fetched and reviewed separately.'
except Exception as exc:
    result['status'] = 'check_failed'
    result['error'] = str(exc)
(OUT/'latest-edition-status.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
if result['status']=='check_failed': raise SystemExit(1)
