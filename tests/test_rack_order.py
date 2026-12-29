"""Overview counters keep their order, values, accessibility and navigation."""
import subprocess
from pathlib import Path


def test_overview_counter_order():
    script = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
let s = fs.readFileSync(process.argv[1], 'utf8');
const countsExpr = s.match(/const counts = data \? (.*) : \[\];/)[1];
s = s.slice(s.indexOf('// Pilotage, ')).replace(/import .*\n/g, '').replace('export default {', 'globalThis.plugin = {');
s += '\nglobalThis.probe = {Rack, setLang: v => config.language=v};';
const h = (type, props, ...children) => typeof type === 'function' ? type({...props, children}) : {type,props:props||{},children:children.flat(Infinity)};
const ctx = {h, sdk:{}, Component:class {}, Fragment:'fragment', HavesomeFactories:{factories:[],withReact:()=>null,css:''}, useState:x=>[typeof x==='function'?x():x,()=>{}], useEffect:()=>{}, useRef:x=>({current:x}), useCallback:x=>x, location:{hash:'',pathname:'/',search:''}, URLSearchParams, Intl, Date, console, localStorage:{getItem:()=>null}, navigator:{}, setTimeout, clearTimeout};
vm.createContext(ctx); vm.runInContext(s,ctx); ctx.probe.setLang('fr');
const data = {a_trier:Array(2).fill({}), a_toi:Array(5).fill({}), counts:{ready:3,running:4,review:0}, projets:[], de_cote:[], hors_projet:[], generated_at:0};
const counts = () => vm.runInNewContext(countsExpr,{data,delivered:6,t:x=>x,plural:()=> 'Other'});
const expected = ['countRackSort','countQueued','countRackRunning','countRackWaiting','countRackDelivered'];
assert.deepEqual(Array.from(counts(), row=>row[1]), expected);
assert.deepEqual(Array.from(counts(), row=>row[0]), [2,3,4,5,6]);
data.counts.review=7;
assert.deepEqual(Array.from(counts(), row=>row[1]), [...expected.slice(0,3),'countRackReview',...expected.slice(3)]);
assert.deepEqual(Array.from(counts(), row=>row[0]), [2,3,4,7,5,6]);
delete data.counts.ready;
assert.equal(counts()[1][0], '—');
const nodes = n => !n || typeof n !== 'object' ? [] : [n,...n.children.flatMap(nodes)];
let selected = null;
const rack = ctx.probe.Rack({data,selected:'',onSelect:x=>selected=x,counts:counts(),narrow:true});
const home = nodes(rack).find(n=>n.props.className==='strip strip-home');
const cells = nodes(home).find(n=>n.props.className==='rack-counts').children;
assert.equal(cells.length,6);
for (const cell of cells) { assert.equal(cell.type,'span'); assert(cell.props['aria-label']); assert.equal(cell.props.title,cell.props['aria-label']); }
home.props.onClick(); assert.equal(selected,'#ensemble');
"""
    subprocess.run(['node', '-e', script, str(Path(__file__).resolve().parents[1] / 'desktop/plugin.js')], check=True)
