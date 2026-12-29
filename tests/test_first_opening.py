"""First opening of a fresh install, against the shipped desktop component."""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_reads_refused_during_the_api_mount_are_sent_again():
    script = r"""
const fs=require('fs'), vm=require('vm'), assert=require('assert');
const src=fs.readFileSync(process.argv[1],'utf8');
const fragment=src.slice(src.indexOf('  const SDK = {fetchJSON'),src.indexOf('  }};',src.indexOf('  const SDK = {fetchJSON'))+5);
let answers, sent;
const ctx={API:'/api/',profileScope:()=>'default',setTimeout:f=>f(),rest:async()=>{sent++;const a=answers.shift();if(a instanceof Error)throw a;return a;}};
vm.runInNewContext(fragment+'\nthis.SDK=SDK;',ctx);
const missing=()=>new Error('Error invoking remote method: Error: 404: {"detail":"Not Found"}');
const run=list=>{answers=list;sent=0;return ctx.SDK.fetchJSON('/api/config')};
(async()=>{
 assert.equal(await run([missing(),'ok']),'ok'); assert.equal(sent,2);
 await assert.rejects(run([missing(),missing()])); assert.equal(sent,2);
 await assert.rejects(run([new Error('404: {"detail":"Project not found."}')])); assert.equal(sent,1);
})().catch(e=>{console.error(e);process.exit(1)});
"""
    subprocess.run(['node', '-e', script, str(ROOT / 'desktop/plugin.js')], check=True)


def test_latest_news_shows_a_delivery_without_a_project():
    script = r"""
const fs=require('fs'), vm=require('vm'), assert=require('assert');
const src=fs.readFileSync(process.argv[1],'utf8');
const fragment=src.slice(src.indexOf('  // A delivery with no project'),src.indexOf('  function TimelineSkeleton('));
const h=(type,props,...kids)=>({type,props:props||{},kids:kids.flat().filter(x=>x!=null&&x!==false)});
const ctx={h,t:k=>k,projectName:n=>n,dayDistance:()=>0,dayLabel:d=>[d],plural:()=>'',cardTitle:(i,x)=>x,cardId:()=>null};
vm.runInNewContext(fragment+'\nthis.Timeline=Timeline;',ctx);
const all=n=>typeof n!=='object'?[n]:[n,...n.kids.flatMap(all)];
const tree=all(ctx.Timeline({onPick(){},projects:[{slug:'',name:'No project',frise:[{day:'2030-01-02',items:[{board:'default',task_id:'t_1',text:'Site is live'}]}]}]}));
assert(tree.includes('Site is live') && tree.includes('No project'));
assert(!tree.some(n=>n.type==='button'), 'no project page to open');
"""
    subprocess.run(['node', '-e', script, str(ROOT / 'desktop/plugin.js')], check=True)
