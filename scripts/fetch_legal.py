#!/usr/bin/env python3
"""Download a pinned official consolidated edition and produce a review-only snapshot."""
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import urllib.request
import zipfile
from xml.etree import ElementTree as ET

URL = 'https://e-seimas.lrs.lt/rs/actualedition/TAIS.441228/MNDuGCHhds/format/MSO2010_DOCX/'
OUT = Path('legal-snapshots')
OUT.mkdir(exist_ok=True)
request = urllib.request.Request(URL, headers={'User-Agent': 'ZvejOK-legal-monitor/1.0 (public legal document)'})
with urllib.request.urlopen(request, timeout=40) as response:
    data = response.read(15_000_001)
    content_type = response.headers.get('Content-Type', '')
if len(data) > 15_000_000 or not data.startswith(b'PK'):
    raise SystemExit('Official DOCX unavailable or unexpected response. No changes published.')
with open(OUT / 'official-edition.docx', 'wb') as file:
    file.write(data)
with zipfile.ZipFile(OUT / 'official-edition.docx') as archive:
    xml = archive.read('word/document.xml')
root = ET.fromstring(xml)
ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
paragraphs = []
for paragraph in root.findall('.//w:p', ns):
    text = ''.join((node.text or '') for node in paragraph.findall('.//w:t', ns))
    if text.strip():
        paragraphs.append(text.strip())
text = '\n'.join(paragraphs)
if 'MĖGĖJŲ ŽVEJYBOS VIDAUS VANDENYSE TAISYKLĖS' not in text.upper() or len(text) < 5000:
    raise SystemExit('Document content failed validation. No changes published.')
(OUT / 'official-edition.txt').write_text(text, encoding='utf-8')
previous = OUT / 'snapshot.json'
old = json.loads(previous.read_text(encoding='utf-8')) if previous.exists() else {}
sha = hashlib.sha256(text.encode('utf-8')).hexdigest()
status = 'first_snapshot' if not old.get('sha256') else ('no_detected_change' if old['sha256'] == sha else 'review_required')
result = {'checked_at': dt.datetime.now(dt.timezone.utc).isoformat(), 'status': status, 'sha256': sha, 'previous_sha256': old.get('sha256'), 'source': URL, 'source_type': 'pinned_official_docx', 'note': 'Pinned edition only: does not discover newer editions. Never auto-publish rules-data.json.'}
previous.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
if status == 'review_required':
    import difflib
    before = (OUT / 'previous-edition.txt').read_text(encoding='utf-8') if (OUT / 'previous-edition.txt').exists() else ''
    diff = difflib.unified_diff(before.splitlines(), text.splitlines(), fromfile='previous', tofile='current', lineterm='')
    (OUT / 'changes.diff').write_text('\n'.join(diff), encoding='utf-8')
(OUT / 'previous-edition.txt').write_text(text, encoding='utf-8')
print(json.dumps(result, ensure_ascii=False))
