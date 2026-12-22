"""Fetch Europe PMC MED metadata and abstracts. Preserve raw query/provenance."""
from pathlib import Path
import requests,json,time,concurrent.futures,datetime
labels=['Randomized Controlled Trial','Systematic Review','Meta-Analysis','Case Reports','Observational Study','Review','Journal Article']
api='https://www.ebi.ac.uk/europepmc/webservices/rest/search'
windows=[(2026,1,9)]+[(y,m,m+3) for m in (1,5) for y in range(2024,2019,-1)]
def fetch(task):
 i,y,a,b=task
 path=Path(f'data/{y}-{a:02}-{i}.json')
 if path.exists():return
 q=f'SRC:MED AND HAS_ABSTRACT:Y AND LANG:eng AND PUB_YEAR:{y} AND FIRST_PDATE:[{y}-{a:02}-01 TO {y}-{b:02}-28] AND PUB_TYPE:"{labels[i]}"'
 for n in range(4):
  try:
   r=requests.get(api,params=dict(query=q,pageSize=500,resultType='core',format='json'),timeout=95)
   r.raise_for_status()
   j=r.json()
   items=j['resultList']['result']
   assert items, 'No records'
   rows=[dict(id=x['id'],title=x.get('title',''),abstractText=x.get('abstractText',''),pubTypeList=x.get('pubTypeList',{}),doi=x.get('doi',''),journalTitle=x.get('journalInfo',{}).get('journal',{}).get('medlineAbbreviation',''),citedByCount=x.get('citedByCount'),isOpenAccess=x.get('isOpenAccess'),authorString=x.get('authorString',''),pubYear=int(x.get('pubYear') or y),source=x['source']) for x in items]
   path.with_suffix('.tmp').write_text(json.dumps(dict(url=r.url,rows=rows),ensure_ascii=False))
   path.with_suffix('.tmp').replace(path)
   print(path,len(items),flush=True);return
  except Exception as e: print('Retry',path,str(e)[:130],flush=True);time.sleep(4*(n+1))
 raise RuntimeError(str(path))
if __name__=='__main__':
 Path('data').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(6) as pool:list(pool.map(fetch,[(i,*w) for w in windows for i in range(7)]))
