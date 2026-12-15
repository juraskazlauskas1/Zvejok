#!/usr/bin/env python3
"""Publish only a human-approved JSON payload, without interpreting legal text."""
import datetime as dt
import hashlib
import json
from pathlib import Path

root = Path('.')
source = root / 'approved' / 'rules-data.json'
approval = root / 'approved' / 'release.json'
target = root / 'rules-data.json'
if not source.is_file() or not approval.is_file():
    raise SystemExit('Missing approved/rules-data.json or approved/release.json')
raw = source.read_bytes()
try:
    data = json.loads(raw)
    meta = json.loads(approval.read_text(encoding='utf-8'))
except (ValueError, UnicodeError) as exc:
    raise SystemExit(f'Invalid JSON: {exc}')
if not isinstance(data, dict) or not data:
    raise SystemExit('Rules data must be a nonempty JSON object')
if not target.is_file():
    raise SystemExit('Existing rules-data.json missing: refusing to create a new schema')
old = json.loads(target.read_text(encoding='utf-8'))
if not isinstance(old, dict):
    raise SystemExit('Current rules-data.json schema is not an object')
# Avoid replacing all existing top-level fields by accident.
missing = set(old) - set(data)
if missing:
    raise SystemExit('Approved payload removes top-level fields: ' + ', '.join(sorted(missing)))
sha = hashlib.sha256(raw).hexdigest()
if meta.get('sha256') != sha:
    raise SystemExit('Approved file checksum mismatch')
for key in ('approved_by', 'approved_at', 'official_source', 'edition_from'):
    if not isinstance(meta.get(key), str) or not meta[key].strip():
        raise SystemExit(f'Missing approval field: {key}')
if not meta['official_source'].startswith('https://'):
    raise SystemExit('Official source must be HTTPS')
for key in ('approved_at', 'edition_from'):
    try:
        dt.date.fromisoformat(meta[key][:10])
    except ValueError:
        raise SystemExit(f'Invalid date: {key}')
# Do not edit the payload, because the checksum covers exact approved bytes.
target.write_bytes(raw)
print(f'Published approved rules-data.json SHA256={sha}')
