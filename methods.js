const rules={
'Systematic review':/\bsystematic review\b/i,
'Meta-analysis':/\bmeta[- ]analys(?:is|es)\b/i,
'Guideline':/\bguidelines?\b/i,
'Review':/\breview\b/i,
'Randomized trial':/\brandomi[sz]ed (?:controlled |clinical |double.blind |placebo.controlled )*(?:trial|study)\b|\bwe randomly assigned\b|\bRCT\b/i,
'Cohort study':/\bcohort (?:study|analysis)\b/i,
'Case-control':/\bcase[- ]control\b/i,
'Cross-sectional':/\bcross[- ]sectional\b/i,
'Case report':/\bcase reports?\b/i,
'Qualitative':/\bqualitative (?:study|analysis|research|interviews?)\b/i,
'Mixed methods':/\bmixed[- ]methods\b/i,
'Observational':/\bobservational (?:study|analysis)\b/i,
'Clinical trial':/\bclinical trial\b/i,
'Machine learning':/\b(?:machine learning|deep learning|neural network)\b/i
}
function classify(p){
 const found={}
 const fields=[['Indexed',p.pubTypeList?.pubType?.join(' / ')||''],['Title',p.title],['Abstract',p.abstractText||'']]
 for(const [name,rx] of Object.entries(rules)){
  for(const [source,t] of fields){
   if(source==='Abstract' && ['Guideline','Review','Case report','Clinical trial'].includes(name))continue
   const m=rx.exec(t)
   if(!m||/(?:non[- ]?|not a |prior |previous |future )$/i.test(t.slice(0,m.index)))continue
   found[name]=source+' · '+m[0];break
  }
 }
 if(found.Guideline || found['Systematic review'] || found['Meta-analysis']) delete found.Review
 if(found.Guideline || found.Review || found['Systematic review'] || found['Meta-analysis']){
  for(const k of Object.keys(found))if(!['Guideline','Review','Systematic review','Meta-analysis'].includes(k))delete found[k]
 }
 if(found['Randomized trial'])delete found['Clinical trial']
 return Object.keys(found).length?found:{Unclassified:'No study design detected'}
}
function predict(text,title=""){
 const tokens=text.toLowerCase().match(/[a-z]{2,}/g)||[],counts=new Map()
 function add(w){if(Object.hasOwn(model.weights,w))counts.set(w,(counts.get(w)||0)+1)}
 tokens.forEach((w,i)=>{add(w);if(i)add(tokens[i-1]+' '+w)})
 const headline=title.toLowerCase().match(/[a-z]{2,}/g)||[]
 headline.forEach((w,i)=>{add('#'+w);if(i)add('#'+headline[i-1]+' '+w)})
 const features=[...counts].map(([w,n])=>[w,(1+Math.log(n))*model.weights[w][0]])
 if(features.length<10)return null
 const norm=Math.sqrt(features.reduce((s,[w,x])=>s+x*x,0))
 const logits=model.bias.map((b,k)=>b+features.reduce((s,[w,x])=>s+x*model.weights[w][k+1],0)/norm)
 const best=logits.indexOf(Math.max(...logits)),score=1/logits.reduce((s,v)=>s+Math.exp(v-logits[best]),0)
 const terms=features.sort(([a,x],[b,y])=>model.weights[b][best+1]*y-model.weights[a][best+1]*x).slice(0,4).map(([w])=>w.replace(/^#/,'Title · '))
 const runner=logits.reduce((k,x,i)=>i!==best&&(k===best||x>logits[k])?i:k,0)
 return {label:model.labels[best],score,terms,alternative:model.labels[runner],secondScore:score*Math.exp(logits[runner]-logits[best])}
}
function analyze(p){
 const methods=classify(p)
 const ml=p.abstractText.length>=250?predict(p.title+' '+p.title+' '+p.abstractText,p.title):null
 if(ml && ml.score>=.7 && ml.label!=='Other' && methods.Unclassified){
  delete methods.Unclassified
  methods[ml.label]='Model estimate · '+ml.score.toFixed(3)+' · '+ml.terms.join(', ')
 }
 return {methods,ml}
}
