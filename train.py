"""Fit on 2020-24 only. No year, journal, index types or other metadata in inputs."""
from pathlib import Path
import numpy as np, json
from scipy.sparse import hstack
from sklearn.preprocessing import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from threadpoolctl import threadpool_limits

names=['Randomized trial','Systematic review','Meta-analysis','Case report','Observational','Review','Other']
rows=json.load(open('data/rows.json'))
tr=[p for p in rows if p['part']=='train']
te=[p for p in rows if p['part'].startswith('test')]
assert max(p['pubYear'] for p in tr)<=2024 and min(p['pubYear'] for p in te)>=2025
def vectorizer(n,m):
    return TfidfVectorizer(token_pattern=r'[a-z]{2,}',ngram_range=(1,2),min_df=m,max_features=n,sublinear_tf=True,norm=None)
body=vectorizer(44000,10)
title=vectorizer(7000,18)
scale=2.25
def vectorize(data,fit):
    a=(body.fit_transform if fit else body.transform)(p['title']+' '+p['title']+' '+p['abstractText'] for p in data)
    b=(title.fit_transform if fit else title.transform)(p['title'] for p in data)
    return normalize(hstack([a,b*scale],format='csr'),copy=False)
with threadpool_limits(1):
    X=vectorize(tr,True)
    print('TF-IDF',X.shape,X.nnz,flush=True)
    clf=LogisticRegression(C=10,max_iter=350,tol=.00005).fit(X,[p['group'] for p in tr])
    del X
    print('iterations',clf.n_iter_,flush=True)
    features=list(body.get_feature_names_out())+['#'+w for w in title.get_feature_names_out()]
    weight=np.hstack([body.idf_,title.idf_*scale])
    model=dict(labels=names,bias=clf.intercept_.round(7).tolist(),weights={w:[round(weight[i],6),*clf.coef_[:,i].round(6).tolist()] for i,w in enumerate(features)})
    Path('model.js').write_text('const model='+json.dumps(model,separators=(',',':'))+'\n')
    pred=clf.predict_proba(vectorize(te,False))
    Path('data/parity.json').write_text(json.dumps({x['id']:[int(v.argmax()),float(v.max())] for x,v in zip(te,pred)}))
