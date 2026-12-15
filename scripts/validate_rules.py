#!/usr/bin/env python3
"""Validate ZvejOK schema v2 and fail closed on unverified publication."""
import argparse
import datetime
import json
from pathlib import Path

FIELDS={'rules':4,'four':2,'two':2,'special':4}
def check_date(s):
    if not isinstance(s,str) or len(s)!=5 or s[2]!='-': raise ValueError('expected MM-DD')
    m,d=map(int,s.split('-'))
    datetime.date(2024,m,d)  # leap year permits 02-29

def validate(data, require_verified=False):
    if not isinstance(data,dict) or data.get('schema_version')!=2: raise ValueError('schema_version must be 2')
    if data.get('status') not in ('unverified_legacy','verified'): raise ValueError('unknown status')
    if require_verified and data['status']!='verified': raise ValueError('cannot publish unverified data')
    if not isinstance(data.get('source'),str) or not data['source'].startswith('https://'): raise ValueError('invalid source')
    if data['status']=='verified':
        if not isinstance(data.get('verified_at'),str): raise ValueError('verified_at missing')
        datetime.date.fromisoformat(data['verified_at'][:10])
    for field,n in FIELDS.items():
        rows=data.get(field)
        if not isinstance(rows,list): raise ValueError(f'{field} must be a list')
        for i,row in enumerate(rows):
            if not isinstance(row,list) or len(row)!=n or not all(isinstance(x,str) and x.strip() for x in row):
                raise ValueError(f'{field}[{i}] must have {n} nonempty strings')
            if field=='rules':
                check_date(row[1]);check_date(row[2])
            if field=='special':
                check_date(row[2]);check_date(row[3])
    if not isinstance(data.get('notice'),str): raise ValueError('notice missing')
    return {k:len(data[k]) for k in FIELDS}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('file')
    p.add_argument('--publish',action='store_true')
    a=p.parse_args()
    obj=json.loads(Path(a.file).read_text(encoding='utf-8'))
    print(json.dumps(validate(obj,a.publish),ensure_ascii=False))
