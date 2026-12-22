from pathlib import Path
import json,csv
from scipy.stats import binomtest
from sklearn.metrics import classification_report
counts=json.load(open('counts.json'))
all_rows=list(csv.DictReader(open('audit.csv')))
assert len(all_rows)==len({r['pmid'] for r in all_rows})==counts['total']
assert sum(r['batch']=='Plus' for r in all_rows)==counts['new']
lines=[]
for split in ('test25','test26'):
    rows=[r for r in all_rows if r['split']==split]
    gold=[r['reference'] for r in rows]
    result={}
    for model in ['max','plus']:
        labels=[r[model+'_prediction'] for r in rows]
        n=sum(x==y for x,y in zip(gold,labels))
        if split=='test25' and model=='max':assert n==2055
        result[model]=n
        lines.append(f'{split} / {model} | {n} / {len(rows)}')
        lines.append(classification_report(gold,labels,digits=4,zero_division=0))
    fixed=sum(r['plus_prediction']==r['reference']!=r['max_prediction'] for r in rows)
    lost=sum(r['max_prediction']==r['reference']!=r['plus_prediction'] for r in rows)
    result.update(fixed=fixed,lost=lost,mcnemar_p=binomtest(fixed,fixed+lost).pvalue if fixed+lost else 1)
    counts[split+'scores']=result
    lines.append(str(result))
Path('summary.json').write_text(json.dumps(counts,indent=2))
Path('metrics.txt').write_text('\n'.join(lines))
print(counts)
