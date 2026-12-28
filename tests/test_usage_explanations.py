"""Exercise the shipped UI functions with distinct project definitions."""
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_usage_definitions_are_visible_in_both_frontends():
    if not shutil.which('node'):
        pytest.skip('node unavailable')
    script = r"""
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const h = (type, props, ...kids) => ({type, props:props || {}, kids});
const flatten = x => x == null || x === false ? '' : Array.isArray(x) ? x.map(flatten).join(' ') : typeof x === 'object' ? (x.kids || []).map(flatten).join(' ') : String(x);
const ctx = {h, text:x=>x, t:(key,args)=>key === 'usageSource' || key === 'figureSource' ? 'Source: '+args.source : key, metrics:[['visites','visites'],['actions','actions'],['inscrits','inscrits']],
  measured:k=>!!k && !k.missing && k.week != null, Flap:()=>{}, button:()=>null, sk:()=>null, formatTime:()=>'', Date,
  useState:init=>[init,()=>{}], config:{language:'fr'}, plural:n=>n>1?'Other':'One', projectName:x=>x, icon:()=>null, stateIcon:()=>null, linked:x=>[x], webUrl:()=>false};
const src = fs.readFileSync(process.argv[1], 'utf8');
const board = src.slice(src.indexOf('  function Board('),src.indexOf('  const mine ='));
const aspect = src.slice(src.indexOf('  function Aspect('),src.indexOf('  // A next-up card:'));
vm.runInNewContext(board+'\n'+aspect+'\nthis.Board=Board; this.Aspect=Aspect; this.usageDetail=usageDetail;',ctx);
const products = [
 {slug:'one',project:'one',name:'One',kpis:{visites:{week:3,about:{source:'visits-db'}},inscrits:{week:1,about:{source:'users-db'}},actions:{week:2,before:1,about:{counts:'Lessons completed',source:'lessons-db'}}}},
 {slug:'two',project:'two',name:'Two',kpis:{visites:{week:4,about:{counts:'Page views',source:'visits-db'}},actions:{week:5,before:4,about:{counts:'Events received',source:'events-db'}}}},
 {slug:'three',project:'three',name:'Three',kpis:{actions:{missing:'unavailable',about:{counts:null,source:'custom-db'}}}}
];
let tree=ctx.Board({products,loading:false,error:'',parked:[]});
const header=tree.kids.flat(Infinity).find(x=>x && x.props && x.props.className === 'board-head');
const headings=header.kids.flat(Infinity).filter(x=>x && x.props && x.props.key);
assert.equal(headings.find(x=>x.props.key === 'visites').props.title, 'Page views');
assert.equal(headings.find(x=>x.props.key === 'inscrits').props.title, 'inscrits · users-db');
assert.equal(headings.find(x=>x.props.key === 'actions').props.title, undefined);
const rows=tree.kids.flat(Infinity).filter(x=>x && x.props && /board-row/.test(x.props.className||''));
assert.equal(rows.length,3);
// The definition is in the cell title and under « How it is computed », not repeated on each row.
const usage=row=>row.kids.flat(Infinity).find(x=>x && x.props && x.props['data-metric'] === 'actions').props.title;
assert.equal(usage(rows[0]),'Lessons completed'); assert.equal(usage(rows[1]),'Events received');
assert(!flatten(rows[0]).includes('Lessons completed'));
const cell=rows[0].kids.flat(Infinity).find(x=>x && x.props && x.props['data-metric'] === 'actions');
assert.equal(cell.type,'button'); assert.equal(cell.props['aria-expanded'],false);
let toggled; ctx.useState=init=>[init,value=>{toggled=value;}];
let clickable=ctx.Board({products,loading:false,error:'',parked:[]}).kids.flat(Infinity).find(x=>x && x.props && x.props['data-slug']==='one').kids.flat(Infinity).find(x=>x && x.props && x.props['data-metric']==='actions');
clickable.props.onClick(); assert.equal(toggled,'one');
assert(!rows[0].kids.some(x=>x && x.props && x.props.className === 'board-detail'));
ctx.useState=()=>['one',()=>{}];
tree=ctx.Board({products,loading:false,error:'',parked:[]});
const opened=tree.kids.flat(Infinity).find(x=>x && x.props && x.props['data-slug']==='one');
assert(flatten(opened).includes('Lessons completed'));
ctx.useState=init=>[init,()=>{}];
const events=[{event:'start',week:2,before:1},{event:'download',week:1,before:0},{event:'constructor',week:3,before:0}, {event:'start',code:'start',label:'<b>chapters finished</b>',week:12,before:7}, {event:'view',code:'view',label:'stories opened',week:7,before:0}, {event:'old',code:'old',label:'old item',week:0,before:2}];
products[0].kpis.actions.events=events;
const summaryRow=ctx.Board({products,loading:false,error:'',parked:[]}).kids.flat(Infinity).find(x=>x && x.props && x.props['data-slug']==='one');
const summary=summaryRow.kids.find(x=>x && x.props && x.props.className==='board-usage');
assert(summary && flatten(summary).includes('12 <b>chapters finished</b>') && flatten(summary).includes('7 stories opened') && !flatten(summary).includes('old item'));
assert(!summary.props.dangerouslySetInnerHTML);
const desktopItems=ctx.usageDetail({events});
assert.equal(new Set(desktopItems.map(x=>x.props.key)).size,events.length);
assert(flatten(desktopItems).includes('<b>chapters finished</b>'));
assert(!ctx.Board({products:products.slice(1),loading:false,error:'',parked:[]}).kids.flat(Infinity).some(x=>x && x.props && x.props.className==='board-usage'));
itemCheck={key:'usage',state:'ok',label:'Usage',summary:'',numbers:[],checks:[],cards:[],links:[],events};
const detailText=flatten(ctx.Aspect({item:itemCheck}));
assert(detailText.includes('parties lancées') && detailText.includes('téléchargement') && detailText.includes('constructor'));
ctx.useState=init=>[init,()=>{}];
const how=tree.kids.flat(Infinity).find(x=>x && x.props && x.props.className === 'figures-how');
const lists=how.kids.flat(Infinity).filter(x=>x && x.type === 'dl');
assert(flatten(lists[0]).includes('Lessons completed') && !flatten(lists[0]).includes('Events received'));
assert(flatten(lists[1]).includes('Events received'));
assert(flatten(lists[2]).includes('definitionMissing'));
let item={key:'usage',state:'ok',label:'Usage',summary:'',numbers:[],checks:[],cards:[],links:[],about:products[0].kpis.actions.about};
assert(flatten(ctx.Aspect({item})).includes('Lessons completed'));
item.about={counts:null,source:'custom-db'};
assert(flatten(ctx.Aspect({item})).includes('definitionMissing'));
const legacy=fs.readFileSync(process.argv[2], 'utf8');
const webCtx={...ctx};
vm.runInNewContext(legacy.slice(legacy.indexOf('  const usageWords ='),legacy.indexOf('  function Products()'))+'\nthis.Kpis=Kpis; this.usageDetail=usageDetail; this.UsageSummary=UsageSummary;',webCtx);
assert(flatten(webCtx.usageDetail({events})).includes('parties lancées'));
assert(flatten(webCtx.usageDetail({events})).includes('<b>chapters finished</b>'));
assert.equal(new Set(webCtx.usageDetail({events}).map(x=>x.props.key)).size,events.length);
assert.equal(webCtx.usageDetail({events:[]}), 'usageNone');
const webTree=webCtx.Kpis({values:products[0].kpis});
const webUsage=webTree.kids.flat(Infinity).find(x=>x && x.props && x.props.key==='actions');
const details=webUsage.kids.find(x=>x && x.type==='details');
assert(details && details.props.name==='pp-usage' && !details.props.open);
assert.equal(details.kids[0].type,'summary');
assert(flatten(details).includes('<b>chapters finished</b>'));
const webSummary=webCtx.UsageSummary({values:products[0].kpis});
assert(webSummary && flatten(webSummary).includes('12 <b>chapters finished</b>') && flatten(webSummary).includes('7 stories opened') && !flatten(webSummary).includes('old item'));
assert(!webSummary.props.dangerouslySetInnerHTML);
assert.equal(webCtx.UsageSummary({values:products[1].kpis}),null);
assert(!webUsage.kids.some(x=>x && x.props && x.props.className==='usage-definition'));
"""
    subprocess.run(['node', '-e', script, str(ROOT / 'desktop/plugin.js'), str(ROOT / 'dashboard/dist/index.js')], check=True)
