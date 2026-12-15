"""Build a self-contained Chinese reader. No downloads or third-party packages."""
from collections import Counter
from pathlib import Path
import json, csv, re, sys
ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
def read_json(name):
    return json.loads((DATA / name).read_text(encoding='utf-8'))
def seconds(t):
    h, m, s = map(int, t.split(':'))
    assert h >= 0 and 0 <= m < 60 and 0 <= s < 60
    return 3600*h + 60*m + s

def build():
    sources = read_json('sources.json')
    clips = sources['youtube']
    journeys = read_json('journeys.json')
    locations = read_json('word-locations.json')
    with (DATA / 'index.csv').open(encoding='utf-8-sig', newline='') as inp:
        headers, *rows = list(csv.reader(inp))
    assert len(set(headers)) == 20
    assert len(rows) == 425 and len(clips) == 15
    assert len({r[19] for r in rows}) == len(rows)
    assert len({r[14] for r in rows}) == 10 and len({r[4] for r in rows}) == 7
    assert Counter(r[0] for r in rows) == dict(G1=79,G2=117,G3=75,G4=148,M1=2,M5=4)
    assert sum(bool(r[11]) for r in rows) == 11
    for n,r in enumerate(rows,1):
        assert len(r)==20 and int(r[3])==n
        key, t = r[0], seconds(r[2])
        vid, duration, date, _ = clips[key]
        assert r[1]==date and r[19]==f'{key}-{t:06d}'
        assert seconds(r[2]) < duration
        assert not (set([r[14]]) & set(r[15].split('|')))
        def link(s): return f'https://www.youtube.com/watch?v={vid}&t={s}s'
        assert r[8]==link(t)
        assert (not r[9] and not r[13]) or (seconds(r[9]) < duration and r[13]==link(seconds(r[9])))
        assert bool(r[16]) == (r[7] in ('已发消息','消息与回应'))
        if r[16]:
            assert r[16]==f'{key}-M{seconds(r[9]):06d}'
        if r[11]:
            assert r[18]==link(int(r[17])) and int(r[17])<duration
        for v in re.findall(r'\d\d:\d\d:\d\d', r[6]):
            assert seconds(v) < duration,(n,v)
    for story in journeys:
        assert re.fullmatch('[a-z]+',story['key'])
        for step in story['steps']:
            assert 1 <= step['id'] <= len(rows)
            assert 0 <= step['sec'] < clips[rows[step['id']-1][0]][1]
    assert len(journeys)==6 and len({v['key'] for v in journeys})==6
    assert len({r[16] for r in rows if r[16]})==6
    assert sum(bool(r[16]) for r in rows)==16
    keys=list(clips)
    for word,buckets in locations.items():
        assert re.fullmatch('[a-z]{2,24}',word)
        assert buckets==sorted(set(buckets))
        for x in buckets:
            assert 0<=x and x%1000*30 < clips[keys[x//1000]][1]
    with (DATA / 'index.en.csv').open(encoding='utf-8-sig', newline='') as inp:
        en_headers, *en_rows = list(csv.reader(inp))
    en_stories = read_json('journeys.en.json')
    labels = read_json('labels.en.json')
    assert len(en_rows) == len(rows) and len(en_headers) == len(headers)
    for zh, en in zip(rows, en_rows):
        assert len(en) == len(zh) and en[5] and en[6]
        assert not re.search(r'[一-鿿]', ''.join(en)), zh[19]
        for i in (0,1,2,3,8,9,11,13,16,17,18,19):
            assert zh[i] == en[i], (zh[19], i)
        for i in (4,7,12,14,15):
            assert en[i] == '|'.join(labels[x] for x in zh[i].split('|') if x)
        assert bool(en[10]) == bool(zh[10])
        assert re.findall(r'\d+:\d+:\d+',zh[6]) == re.findall(r'\d+:\d+:\d+',en[6])
    def steps(items):
        return [(j['key'], [(s['id'],s['sec']) for s in j['steps']]) for j in items]
    assert steps(journeys) == steps(en_stories)
    assert not re.search(r'[一-鿿]', json.dumps(en_stories,ensure_ascii=False))
    data = dict(**sources, en=dict(rows=en_rows, headers=en_headers, stories=en_stories, labels=labels), headers=headers,rows=rows, stories=journeys,idx=locations)
    template=(ROOT/'web'/'reader.html').read_text(encoding='utf-8')
    assert template.count('/*DATA*/')==1
    html=template.replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c'))
    from call_reader import render
    assert html.count('<main class="wrap"') == 1
    html=html.replace('<main class="wrap"',render()+'<main class="wrap"')
    path=ROOT/'docs'/'index.html'
    if '--check' in sys.argv:
        assert html == path.read_text(encoding='utf-8'), 'Rebuild docs/index.html'
    else:
        path.write_text(html,encoding='utf-8')
    print(f'{len(rows)} segments / {len(journeys)} case studies / {len(locations)} terms. OK')
if __name__=='__main__': build()
