"""Build fixed splits, preserving all Max labels and rows."""
import csv, hashlib, json, re
from pathlib import Path
from collections import Counter
from collect import windows,labels

def clean(s):
    return re.sub(r'\s+',' ',re.sub(r'</?[a-zA-Z][^<>]*>',' ',s or '')).strip()
def norm(s):
    return re.sub('[^a-z0-9]','',s.lower())
def digest(t):
    return hashlib.sha256(t.encode()).hexdigest()
def keys(p):
    k={'p'+p['id'],'t'+digest(norm(p['title'])),'a'+digest(norm(p['abstractText']))}
    if p.get('doi'):k.add('d'+p['doi'].lower().strip())
    return k

base=json.load(open('data/max.json'))
assert len(base)==20696
seen=set()
for p in base:
    k=keys(p)
    assert not seen&k
    seen.update(k)
    p['batch']='Max'
    if p['part']=='test':p['part']='test25'
prior=seen.copy()
rows=list(base)
queries=[]
excluded=[]
counts=Counter()
for year,m,end in windows:
    for i in range(7):
        f=Path(f'data/{year}-{m:02}-{i}.json')
        data=json.loads(f.read_text())
        keep=0
        for p in data['rows']:
            counts['raw']+=1
            p['title']=clean(p['title']);p['abstractText']=clean(p['abstractText'])
            types=(p.get('pubTypeList') or {}).get('pubType',[])
            k=keys(p)
            why=None
            if p['source']!='MED' or p['pubYear']!=year or not types or not norm(p['title']) or len(p['abstractText'])<250:why='incomplete'
            elif prior&k:why='in_max'
            elif seen&k:why='duplicate'
            if why:
                counts[why]+=1
                excluded.append([f.stem,p['id'],why])
                continue
            seen.update(k)
            keep+=1
            p['batch']='Plus'
            p['group']=next((idx for idx in (2,1,0,3,4,5) if labels[idx] in types),6)
            p['part']='test26' if year==2026 else 'train'
            p['query']=f.stem
            rows.append(p)
        queries.append([f.stem,year,labels[i],len(data['rows']),keep,data['url']])
for name,header,vals in [('queries.csv',['batch','year','type','raw','added','url'],queries),('excluded.csv',['batch','pmid','reason'],excluded)]:
    with open(name,'w',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(vals)
counts.update(p['part'] for p in rows)
counts['new']=len(rows)-len(base)
counts['total']=len(rows)
counts['addedTrain']=counts['train']-17295
print(counts,flush=True)
assert counts['new']>=20000 and counts['addedTrain']>=20000
assert counts['test25']==2393 and counts['test26']>=1000
assert counts['raw']==sum(counts[k] for k in ['new','incomplete','in_max','duplicate'])
Path('data/rows.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
Path('counts.json').write_text(json.dumps(counts,indent=2))
