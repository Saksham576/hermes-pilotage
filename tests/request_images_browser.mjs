// Real React and Chromium; REACT_ESM_DIR and NODE_PATH or PW_MODULE expose dependencies.
import {readFile} from 'node:fs/promises';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const {chromium}=createRequire(import.meta.url)(process.env.PW_MODULE || 'playwright');
const src=await readFile(new URL('../desktop/plugin.js',import.meta.url),'utf8');
const part=(a,b)=>src.slice(src.indexOf(a),src.indexOf(b));
const main=`import React from '/react.js'; import {createRoot} from '/react-dom.js';
const {useState,useEffect,useRef,useCallback}=React, h=React.createElement;
const t=k=>k, text=x=>x, icon=()=>null, loadingBox=()=>null, sk=()=>null;
const useVoice=()=>({state:'idle',active:false,cancel(){}}), ProjectPicker=()=>null;
const button=(label,fn,cls,disabled)=>h('button',{type:'button',onClick:fn,className:cls,disabled},label);
const cardId=()=>null, readError=e=>e.message, API='/';
const SDK={fetchJSON:async(u,o)=>{window.requests.push(JSON.parse(o.body)); if(window.fail) throw Error('failed'); return {board:'b',task_id:'t'};}};
${part('  const DRAFT = ', '  function useOutbox(')}
${part('  function useImages(', '  function Row(')}
${part('  function Ask(', '  function RequestForm(')}
function App(){const [shown,setShown]=useState(true); return h(React.Fragment,null,h('button',{id:'mount',onClick:()=>setShown(!shown)},'toggle'),shown&&h(Ask,{projects:[],reload:async()=>{}}));}
window.requests=[]; createRoot(document.getElementById('root')).render(h(App));`;
const browser=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium',args:['--no-sandbox']});
try {
 const page=await browser.newPage();
 await page.route('http://request.test/**',async route=>{const p=new URL(route.request().url()).pathname; if(p==='/react.js'||p==='/react-dom.js') return route.fulfill({contentType:'text/javascript',body:await readFile(process.env.REACT_ESM_DIR+p)}); if(p==='/main.js') return route.fulfill({contentType:'text/javascript',body:main}); return route.fulfill({contentType:'text/html',body:'<div id="root"></div><script type="importmap">{"imports":{"react":"/react.js"}}</script><script type="module" src="/main.js"></script>'});});
 await page.goto('http://request.test/'); await page.locator('.ask-open').click();
 await page.locator('textarea').fill('keep this');
 await page.locator('input[type=file]').setInputFiles({name:'one.png',mimeType:'image/png',buffer:Buffer.from('first image')});
 await page.locator('.composer-thumb img').waitFor({state:'attached'}); await page.locator('#mount').click(); await page.locator('#mount').click();
 await page.locator('.composer-thumb img').waitFor({state:'attached',timeout:3000});
 await page.evaluate(()=>window.fail=true); await page.getByText('send',{exact:true}).click(); await page.getByRole('alert').waitFor();
 assert.equal(await page.locator('.composer-thumb img').count(),1); await page.evaluate(()=>window.fail=false); await page.getByText('send',{exact:true}).click();
 await page.locator('.ask-sent').waitFor(); assert.equal((await page.evaluate(()=>window.requests.at(-1))).images[0].name,'one.png');
 await page.getByText('another',{exact:true}).click(); assert.equal(await page.locator('.composer-thumb img').count(),0);
 await page.locator('input[type=file]').setInputFiles({name:'remove.png',mimeType:'image/png',buffer:Buffer.from('remove')});
 await page.locator('.composer-thumb img').waitFor({state:'attached'}); await page.getByRole('button',{name:'removeImage'}).click();
 await page.locator('#mount').click(); await page.locator('#mount').click(); await page.locator('.ask-open').click();
 assert.equal(await page.locator('.composer-thumb img').count(),0);
 assert.equal(await page.evaluate(()=>Object.values(localStorage).some(v=>v.includes('cmVtb3Zl'))),false);
 await page.locator('.ask-x').click();
 const transfer=await page.evaluateHandle(()=>{const d=new DataTransfer();d.items.add(new File(['second image'],'two.png',{type:'image/png'}));return d;});
 await page.locator('.ask-open').dispatchEvent('dragover',{dataTransfer:transfer}); await page.locator('.ask-open').dispatchEvent('drop',{dataTransfer:transfer});
 await page.locator('.ask-panel').waitFor(); await page.locator('.composer-thumb img').waitFor({state:'attached'});
 await page.locator('textarea').fill('drop'); await page.getByText('send',{exact:true}).click(); await page.locator('.ask-sent').waitFor();
 assert.equal((await page.evaluate(()=>window.requests.at(-1))).images[0].name,'two.png');
 await page.getByText('another',{exact:true}).click(); await page.locator('textarea').fill('no image'); await page.getByText('send',{exact:true}).click(); await page.locator('.ask-sent').waitFor();
 assert.deepEqual((await page.evaluate(()=>window.requests.at(-1))).images,[]);
 await page.getByText('another',{exact:true}).click();
 await page.locator('.ask-head').evaluate(el=>{const d=new DataTransfer();d.items.add(new File(['pasted image'],'paste.png',{type:'image/png'}));el.dispatchEvent(new ClipboardEvent('paste',{bubbles:true,cancelable:true,clipboardData:d}));}); await page.locator('.composer-thumb img').waitFor({state:'attached',timeout:3000});
 await page.locator('textarea').fill('paste'); await page.getByText('send',{exact:true}).click(); await page.locator('.ask-sent').waitFor();
 assert.equal((await page.evaluate(()=>window.requests.at(-1))).images[0].name,'paste.png');
 await page.reload(); await page.locator('.ask-open').click(); await page.locator('textarea').fill('delayed image');
 await page.evaluate(()=>{const Native=window.FileReader; window.FileReader=class extends Native {readAsDataURL(file){window.releaseRead=()=>super.readAsDataURL(file);}};});
 await page.locator('input[type=file]').setInputFiles({name:'delayed.png',mimeType:'image/png',buffer:Buffer.from('delayed image')});
 await page.waitForFunction(()=>typeof window.releaseRead==='function'); await page.locator('#mount').click(); await page.locator('#mount').click();
 assert.equal(await page.getByText('send',{exact:true}).isDisabled(),true);
 await page.evaluate(()=>window.releaseRead()); await page.locator('.composer-thumb img').waitFor({state:'attached',timeout:3000});
 await page.getByText('send',{exact:true}).click(); await page.locator('.ask-sent').waitFor();
 assert.equal((await page.evaluate(()=>window.requests.at(-1))).images[0].name,'delayed.png');
 await page.locator('#mount').click(); await page.locator('#mount').click(); await page.locator('.ask-open').click();
 assert.equal(await page.locator('.composer-thumb img').count(),0);
 console.log('PASS remount, failure retention, closed drop, image-free send, header paste, delayed read');
} finally {await browser.close();}
