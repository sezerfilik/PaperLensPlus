const vm=require('vm'),fs=require('fs'),assert=require('assert')
const code=fs.readFileSync('PaperLensPlus.html','utf8').split('<script>').slice(1).map(t=>t.split('</script>')[0]).join('\n')
const elements={},get=id=>elements[id]??={value:'',checked:false,selectedIndex:0,remove(){},classList:{toggle(){}},clientWidth:200,clientHeight:100,getContext:()=>({beginPath(){},arc(){},fill(){}})}
const ctx=vm.createContext({document:{getElementById:get,querySelectorAll:()=>[]},window:{},console,Blob,Response,DecompressionStream,atob,location:{host:''}})
const run=s=>vm.runInContext(s,ctx)
;(async()=>{
await run(code)
console.log(get('total').textContent,get('notice').textContent)
assert.equal(run('shown.length'),require('./counts.json').total)
assert.equal(run('new Set(shown.map(p=>p.url)).size'),require('./counts.json').total)
get('added').checked=true;run('render()')
assert.equal(run('shown.length'),require('./counts.json').new)
get('added').checked=false
get('predicted').value='Meta-analysis';run('render()')
assert(run("shown.length>0&&shown.every(p=>p.ml.label==='Meta-analysis')"))
get('predicted').value=''
get('mlfilter').value='close';run('render()')
assert(run("shown.length>0&&shown.every(p=>p.ml.score-p.ml.secondScore<=0.10)"))
get('mlfilter').value=''
get('detail').showModal=()=>{}
get('report').onclick()
assert(get('info').innerHTML.includes('84.21%'))
get('q').value='"heart failure" -diabetes'
await run('run()')
console.log('filtered',run('shown.length'))
assert(run('shown.length>0 && shown.every(p=>!(p.title+p.abstract).toLowerCase().includes("diabetes"))'))
get('from').value='2024';run('render()')
assert(run('shown.length>0 && shown.every(p=>p.year>=2024)'))
console.log('2024+',run('shown.length'))
get('q').value='';get('from').value='';await run('run()')
run("selected.add('Randomized trial');render()")
assert(run("shown.length>0 && shown.every(p=>p.methods['Randomized trial'])"))
console.log('trial filter',run('shown.length'))
})().catch(e=>{console.error(e.message);process.exitCode=1})
