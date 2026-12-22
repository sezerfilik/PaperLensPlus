const fs=require('fs'),assert=require('assert')
function engine(a,b){
 return Function(fs.readFileSync(a,'utf8')+fs.readFileSync(b,'utf8')+';return {predict,analyze,model}')()
}
const prev=engine('max.js','max_methods.js'),cur=engine('model.js','methods.js')
const rows=require('./data/rows.json'), counts=require('./counts.json'), check=require('./data/parity.json')
const names=cur.model.labels
const out=fs.openSync('archive.json','w')
fs.writeSync(out,'[')
const csv=['pmid,url,year,batch,split,reference,max_prediction,plus_prediction,plus_score,alternative,second_score,query_batch']
let tested=0
for(const [idx,p] of rows.entries()){
 const {methods,ml}=cur.analyze(p)
 let old=''
 if(p.part.startsWith('test')){
  const text=p.title+' '+p.title+' '+p.abstractText
  old=prev.predict(text)?.label||'No prediction'
  const [answer,score]=check[p.id]
  assert(ml && names[answer]===ml.label && Math.abs(score-ml.score)<0.00001,p.id)
  tested++
 }
 csv.push([p.id,'https://europepmc.org/article/MED/'+p.id,p.pubYear,p.batch,p.part,names[p.group],old,ml?.label,ml?.score.toFixed(7),ml?.alternative,ml?.secondScore.toFixed(7),p.query||'Max'].join(','))
 if(idx)fs.writeSync(out,',')
 fs.writeSync(out,JSON.stringify({...p,methods,ml}))
 if((idx+1)%10000===0)console.log('Inferred',idx+1)
}
fs.writeSync(out,']')
fs.closeSync(out)
assert.equal(tested,counts.test25+counts.test26)
console.log('Python-JS checks passed:',tested)
fs.writeFileSync('audit.csv',csv.join('\r\n'))
