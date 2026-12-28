// Exercise the real rack states with React and delayed overview responses.
const fs = require('fs'), path = require('path'), assert = require('assert');
const VERSION = 'v' + /^version: (.+)$/m.exec(require('fs').readFileSync(require('path').join(__dirname, '../plugin.yaml'), 'utf8'))[1];
const {chromium} = require(process.env.PW_MODULE || 'playwright'), react = process.env.REACT_ESM_DIR;
const source = fs.readFileSync(path.join(__dirname, '../desktop/plugin.js'), 'utf8') + '\nexport {Body, Rack};';
const html = `<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><style>:root{--ui-text-primary:#eee;--ui-text-secondary:#aaa;--color-border:#888}body{margin:0}</style><script type="importmap">{"imports":{"react":"/react.js","react-dom/client":"/react-dom.js","@hermes/plugin-sdk":"/sdk.js"}}</script><div id="root"></div><script type="module" src="/entry.js"></script>`;
const entry = `import React from 'react'; import {createRoot} from 'react-dom/client'; import plugin, {Body, Rack} from './plugin.js';
window.pending=[]; window.resolveOverview=ok=>{const p=pending.shift();ok?p.resolve({generated_at:Math.floor(Date.now()/1000),projets:[],projects:[],a_toi:[],a_trier:[],hors_projet:[],de_cote:[],boards:{},profiles:[]}):p.reject(Error('offline'));};
plugin.register({onDispose(){},registerMany(){},storage:{get:(k,d)=>d,set(){}},rest:p=>p.split('?')[0]==='/config'?Promise.resolve({language:'en',timezone:'UTC',modules:{},warnings:['example warning']}):p.startsWith('/overview')?new Promise((resolve,reject)=>pending.push({resolve,reject})):new Promise(()=>{})});
const root=createRoot(document.getElementById('root')); root.render(React.createElement(Body));
window.showUpdating=()=>root.render(React.createElement('div',{className:'pilotage'},React.createElement(Rack,{data:{generated_at:Math.floor(Date.now()/1000),projets:[],a_trier:[],hors_projet:[],de_cote:[]},updating:true,counts:[],doneDays:7})));`;
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});
try {for(const width of [1280,390]) for(const ok of [true,false]) {
 const context=await browser.newContext({viewport:{width,height:900},reducedMotion:'reduce'}),page=await context.newPage(),errors=[]; page.on('pageerror',e=>errors.push(e.message));
 await page.route('http://pilotage.test/**',route=>{const name=new URL(route.request().url()).pathname.slice(1);const files={'':html,'entry.js':entry,'plugin.js':source,'sdk.js':'export const host={}, ROUTES_AREA="routes", SIDEBAR_NAV_AREA="sidebar";'};const file=path.join(react,name);const body=files[name]??(name.endsWith('.js')&&fs.existsSync(file)?fs.readFileSync(file,'utf8'):undefined);return route.fulfill({status:body===undefined?404:200,contentType:name.endsWith('.js')?'text/javascript':'text/html',body:body||''});});
 await page.goto('http://pilotage.test/#/pilotage'); await page.locator('.rack-skeleton .rack-version').waitFor();
 const badge=page.locator('.rack-header .rack-version'); assert.equal(await badge.innerText(),VERSION);
 const style=await badge.evaluate(n=>{const s=getComputedStyle(n);return [s.display,s.marginLeft,s.verticalAlign,s.padding,s.borderTopWidth,s.borderRadius,s.fontSize,s.fontWeight,s.whiteSpace]});
 assert.deepEqual(style,['inline-block','8px','middle','1px 6px','1px','6px','12px','400','nowrap']);
 const glint=page.locator('.rack-skeleton .sk-glint').first(); const before=await glint.evaluate(n=>getComputedStyle(n).transform); await page.waitForTimeout(350); assert.notEqual(await glint.evaluate(n=>getComputedStyle(n).transform),before,'skeleton moves in reduced motion');
 await page.waitForFunction(()=>pending.length>0); await page.evaluate(v=>resolveOverview(v),ok); await page.waitForFunction(()=>!document.querySelector('.rack-skeleton'));
 assert.equal(await badge.innerText(),VERSION); assert.equal(await page.locator('.rack-header h1 .rack-version').count(),1);
 if(ok){assert.equal(await page.locator('.rack-heading .rack-time').count(),1); assert.equal(await page.locator('.rack-header .config-warnings').count(),1); assert.equal(await page.locator('.rack-heading + .rack-search').count(),1); const boxes=await page.locator('.rack-heading').evaluate(n=>[...n.children].map(c=>{const r=c.getBoundingClientRect();return {x:r.x,y:r.y,right:r.right}})); assert(boxes[1].x>=boxes[0].right-1 || boxes[1].y>boxes[0].y,'time is right or wrapped'); await page.evaluate(()=>showUpdating()); await page.locator('.rack-heading .rack-time .rack-updating').waitFor(); assert.equal(await page.locator('.rack-header .rack-updating').count(),1);}
 assert.deepEqual(errors,[]); await context.close(); console.log('rack',width,ok?'ready':'error');
}} finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
