"""Regenerate model inputs from the supplied dashboard. No live API required."""
from pathlib import Path
import base64, gzip, json
h=Path('PaperLensPlus.html').read_text()
encoded=h.split('const blocks=',1)[1].split('\n',1)[0]
pages=json.loads(encoded)
rows=[]
for page in pages:
    for p in json.loads(gzip.decompress(base64.b64decode(page))):
        p.pop('methods',None);p.pop('ml',None)
        rows.append(p)
Path('data').mkdir(exist_ok=True)
# Use source order of the audit log to reproduce the original training sequence.
import csv
by_id={p['id']:p for p in rows}
rows=[by_id[r['pmid']] for r in csv.DictReader(open('audit.csv'))]
assert len(rows)==len(by_id)==json.load(open('counts.json'))['total']
Path('data/rows.json').write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':')))
base=[p.copy() for p in rows if p['batch']=='Max']
for p in base:
    if p['part']=='test25':p['part']='test'
    p.pop('batch')
Path('data/max.json').write_text(json.dumps(base,ensure_ascii=False,separators=(',',':')))
print('Extracted',len(rows),'records')
