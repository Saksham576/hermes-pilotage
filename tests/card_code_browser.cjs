const fs=require('fs'),path=require('path'),assert=require('assert');
const {chromium}=require(process.env.PW_MODULE || 'playwright'),react=process.env.REACT_ESM_DIR;
const source=fs.readFileSync(path.join(__dirname,'../desktop/plugin.js'),'utf8')+'\nexport {CardSheet};';
const html=`<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1"><script type="importmap">{"imports":{"react":"/react.js","react-dom/client":"/react-dom.js","@hermes/plugin-sdk":"/sdk.js"}}</script><div id="root"></div><script type="module" src="/entry.js"></script>`;
const content='  <img src=x onerror=alert(1)>\r\n'+ 'long-command-'.repeat(80)+'\r\n\r\n';
const entry=`import React from 'react';import {createRoot} from 'react-dom/client';import plugin,{CardSheet} from './plugin.js';
const code=${JSON.stringify(content)}, fenced='Before\\r\\n\`\`\`sh\\r\\necho hello\\r\\n\`\`\`\\r\\n\`\`\`sh\\r\\n'+code+'\`\`\`\\r\\nAfter';
plugin.register({onDispose(){},registerMany(){},storage:{get:(k,d)=>d,set(){}},rest:async()=>({board:'default',task_id:'t_example',title:'Example',status:'ready',body:fenced,task:{status:'ready'},comments:[{id:1,author:'agent',body:fenced,created_at:10}],attachments:[],links:{parents:[],children:[]}})});
createRoot(document.getElementById('root')).render(React.createElement('div',{className:'pilotage'},React.createElement(CardSheet,{item:{board:'default',task_id:'t_example'},close(){}})));`;
(async()=>{const browser=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});try{
for(const width of [1280,390]){
 const context=await browser.newContext({viewport:{width,height:900},hasTouch:width<500,reducedMotion:'reduce',permissions:['clipboard-read','clipboard-write']}),page=await context.newPage(),errors=[];page.on('pageerror',e=>errors.push(e.message));
 await page.route('http://localhost:8765/**',r=>{const n=new URL(r.request().url()).pathname.slice(1),map={'':html,'entry.js':entry,'plugin.js':source,'sdk.js':'export const host={}, ROUTES_AREA="routes", SIDEBAR_NAV_AREA="sidebar";'};let body=map[n];if(['react.js','react-dom.js'].includes(n))body=fs.readFileSync(path.join(react,n),'utf8');return r.fulfill({status:body===undefined?404:200,contentType:n.endsWith('.js')?'text/javascript':'text/html',body:body||''})});
 await page.goto('http://localhost:8765/');await page.locator('.sheet-update-body .rich-code').first().waitFor();
 assert.equal(await page.locator('.rich-code').count(),6,'description, latest update, comment');
 assert.equal(await page.locator('.rich-code img').count(),0,'code is text, not HTML');
 const blocks=page.locator('.sheet-update-body .rich-code');
 for (const block of await blocks.all()) {
  const layout=await block.evaluate(e=>{const box=e.getBoundingClientRect(),pre=e.querySelector('pre').getBoundingClientRect(),button=e.querySelector('button').getBoundingClientRect(),code=e.querySelector('code').getBoundingClientRect();return {height:box.height,top:code.top-box.top,preRight:pre.right,buttonLeft:button.left,buttonTop:button.top-box.top};});
  assert(layout.top<20,`code starts beside button, not beneath it: ${JSON.stringify(layout)}`);
  assert(layout.buttonTop<10 && layout.preRight<=layout.buttonLeft+1,`button does not overlap code: ${JSON.stringify(layout)}`);
 }
 assert((await blocks.first().boundingBox()).height<=60,'single-line block is compact');
 const pre=blocks.nth(1).locator('pre');assert(await pre.evaluate(e=>e.scrollWidth>e.clientWidth));
 await pre.evaluate(e=>{e.scrollLeft=e.scrollWidth});assert(await pre.evaluate(e=>e.scrollLeft>0),'code scrolls horizontally');
 assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'page fits viewport');
 const shortButton=blocks.first().locator('.rich-code-copy');await shortButton.click();await shortButton.getByText('Copied',{exact:true}).waitFor();
 assert.equal(await page.evaluate(()=>navigator.clipboard.readText()),'echo hello\r\n');
 const button=blocks.nth(1).locator('.rich-code-copy');assert.equal(await button.getAttribute('aria-label'),'Copy code');
 assert((await button.boundingBox()).width>=44);await button.click();await button.getByText('Copied',{exact:true}).waitFor();
 assert(await blocks.nth(1).evaluate(e=>e.querySelector('pre').getBoundingClientRect().right<=e.querySelector('button').getBoundingClientRect().left+1),'feedback does not overlap code');
 assert.equal(await page.evaluate(()=>navigator.clipboard.readText()),content,'clipboard preserves exact line endings and whitespace');
 await page.evaluate(()=>{Object.defineProperty(navigator,'clipboard',{value:{writeText:async()=>{throw Error('denied')}}});document.execCommand=()=>false});
 await button.click();await page.getByText('Could not copy',{exact:true}).waitFor();assert.deepEqual(errors,[]);await context.close();
 console.log('card code browser '+width+': ok');
}
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});
