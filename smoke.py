"""Verify real browser, independent checks and peer DSL without calling an agent."""
import tempfile
from pathlib import Path
from arena import evaluate
PAGE="""<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><input data-testid=title id=title1><select data-testid=priority id=pri><option>P1<option>P2<option>P3<option>P4</select><button data-testid=create id=create1>Create</button>
<input data-testid=search id=query><select data-testid=filter id=filter1><option>all<option>open<option>resolved</select>
<div id=stats></div><div id=rows></div><script>
const data=JSON.parse(localStorage.demo||'[]')
function elem(parent,type,id,t){
 let x=document.createElement(type);x.dataset.testid=id;x.textContent=t;parent.append(x);return x
}
function draw(){
 rows.replaceChildren();stats.replaceChildren()
 let opened=data.filter(x=>x.status==='open').length
 ;[data.length,opened,data.length-opened].forEach((n,j)=>elem(stats,'span',['total','open-count','resolved-count'][j],n))
 data.filter(x=>x.name.toLowerCase().includes(query.value.toLowerCase())&&(filter1.value==='all'||x.status===filter1.value)).forEach(x=>{
 let r=elem(rows,'div','incident','')
 for(let k of ['name','severity','status'])elem(r,'div',k,x[k])
 elem(r,'button','toggle','Change').onclick=()=>{x.status=x.status==='open'?'resolved':'open';draw()}
 })
 localStorage.demo=JSON.stringify(data)
}
create1.onclick=()=>{if(title1.value.trim())data.push({name:title1.value.trim(),status:'open',severity:pri.value});title1.value='';draw()}
query.oninput=filter1.onchange=draw;draw()
</script>"""
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/'index.html'
    f.write_text(PAGE,encoding='utf8')
    res=evaluate(f)
    if len(res)!=8 or any(x[1]!='PASS' for x in res):raise SystemExit(str(res))
    res=evaluate(f,[dict(name='works',steps=[['add','Sample','P1'],['counts',1,1,0]]),dict(name='incorrect',steps=[['visible',999]])])
    if [r[1] for r in res]!=['PASS','FAIL']:raise SystemExit(str(res))
    print('Verified 8 checks, one positive peer test and one intentional negative.')
