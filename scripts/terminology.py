"""Offline NEXA terminology lookup. Never pass patient data."""
import datetime
import json
import sys
from pathlib import Path

DATA = json.loads((Path(__file__).resolve().parents[1] / "shared/medical-terminology.json").read_text(encoding="utf-8"))


def lookup(term, lang, version=None):
    hits = [t for t in DATA['terms'] if term.strip().casefold() in
            {s.casefold() for s in [t['code'], *t['aliases'], *t['labels'].values()]}]
    if len(hits) != 1 or lang not in DATA['locales']:
        return {"status": "review", "original": term}
    t = hits[0]
    coding = t.get('coding')
    if version and version != (coding['version'] if coding else DATA['version']):
        return {"status": "review", "original": term}
    return dict(status="matched", term=t["code"], label=t["labels"][lang], language=lang,
                dictionary=DATA["version"], basis=t["enBasis"] if lang == 'en' else 'Med123',
                classification=t['basis'], coding=coding)


def audit():
    terms = DATA['terms']
    assert len(set(t['code'] for t in terms)) == len(terms)
    assert DATA['history'][-1]['version'] == DATA['version']
    active = {s['id'] for s in DATA['standards'] if s['status'] in ('current','local','pinned')}
    for t in terms:
        assert t['basis'] in active and all(t['labels'][k].strip() for k in DATA['locales'])
        if 'coding' in t:
            c = t['coding']
            assert all(c[k] for k in ('system','version','code','display'))
            assert any(s['id'] == t['basis'] and s['version'] == c['version'] for s in DATA['standards'])
    for p in DATA['preview']:
        assert not p['default'] and lookup(p['code'],'en')['status'] == 'review'
    assert lookup('三甲', 'en')['term'] == 'CN-3A'
    assert lookup('三级医院','en')['term'] == 'CN-3'
    assert lookup('5A11','en','2026-01')['coding']['code'] == '5A11'
    assert lookup('5A11','en','wrong')['status'] == 'review'
    return {"version": DATA['version'], "review_due": [s['id'] for s in DATA['standards']
            if datetime.date.fromisoformat(s['reviewBy']) <= datetime.date.today()]}


if __name__ == '__main__':
    if sys.argv[1:] == ['--audit']:
        result = audit()
    elif len(sys.argv) in (3,4):
        result = lookup(*sys.argv[1:])
    else:
        sys.exit("usage: terminology.py --audit | TERM LANGUAGE [VERSION]")
    print(json.dumps(result, ensure_ascii=False))

