const assert=require('assert/strict');
const fs=require('node:fs'), path=require('node:path'),{spawn}=require('node:child_process');
const ver='keymap',file=process.argv[2];
if(!file)throw new Error('Pass the full file:// or https:// URL of the built app');;
const os=require('node:os'), shotDir=process.env.CUE_SCREENSHOTS;
const profile=fs.mkdtempSync(path.join(os.tmpdir(),'christmas-cue-test-'));
const chrome=spawn(process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',['--headless=new','--disable-background-timer-throttling','--disable-renderer-backgrounding','--disable-backgrounding-occluded-windows','--disable-popup-blocking','--no-first-run','--no-default-browser-check','--window-size=1280,850','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--remote-debugging-port=0','--user-data-dir='+profile,file],{windowsHide:true,stdio:['ignore','ignore','pipe']});
chrome.stderr.on('data',()=>{}); const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function wait(fn,msg,time=22000) {const t=Date.now();while(Date.now()-t<time){let result;try{result=await fn()}catch{}if(result)return result;await sleep(140);}throw Error(msg);}
async function connect(url){const ws=new WebSocket(url);await new Promise((a,b)=>{ws.addEventListener('open',a,{once:true});ws.addEventListener('error',b,{once:true});});let id=0;const pending=new Map;ws.addEventListener('message',({data})=>{const m=JSON.parse(data);if(m.id&&pending.has(m.id)){const [a,b]=pending.get(m.id);pending.delete(m.id);m.error?b(Error(m.error.message)):a(m.result);}});const cmd=(method,params={})=>new Promise((a,b)=>{const n=++id;pending.set(n,[a,b]);ws.send(JSON.stringify({id:n,method,params}));});const evalx=async expression=>(await cmd('Runtime.evaluate',{expression,returnByValue:true})).result.value;
return {ws,cmd,evalx,shot:async n=>{if(shotDir){fs.mkdirSync(shotDir,{recursive:true});fs.writeFileSync(path.join(shotDir,ver+'-'+n+'.png'),Buffer.from((await cmd('Page.captureScreenshot',{format:'png',fromSurface:true})).data,'base64'));}},
keyPage:async (code,shift=false)=>{await cmd("Page.bringToFront");const vk=code==="PageUp"?33:34;for(const type of ["keyDown","keyUp"])await cmd("Input.dispatchKeyEvent",{type,key:code,code,windowsVirtualKeyCode:vk,nativeVirtualKeyCode:vk,modifiers:shift?8:0});},key3:async key=>{await cmd('Page.bringToFront');const code='Key'+key.toUpperCase(),vk=key.toUpperCase().charCodeAt(0);for(const type of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type,key,code,windowsVirtualKeyCode:vk,nativeVirtualKeyCode:vk});},click:async (selector,frame=false)=>{await cmd('Page.bringToFront');const pt=await evalx(`(()=>{const f=${frame?'document.querySelector("iframe.active")':'null'};const el=(f?.contentDocument??document).querySelector(${JSON.stringify(selector)});if(!el||!el.getClientRects().length)return null;el.scrollIntoView({block:'center'});const r=el.getBoundingClientRect(),fr=f?.getBoundingClientRect();return {x:r.x+r.width/2+(fr?.x||0),y:r.y+r.height/2+(fr?.y||0)}})()`);if(!pt)throw Error('Not visible: '+selector);for(const type of ['mousePressed','mouseReleased']) await cmd('Input.dispatchMouseEvent',{type,...pt,button:'left',clickCount:1});},
key:async(k,shift=false)=>{await cmd('Page.bringToFront');let code={x:'KeyX',a:'KeyA',s:'KeyS',d:'KeyD',p:'KeyP',f:'KeyF',r:'KeyR',Escape:'Escape',' ':'Space','=':'Equal','-':'Minus',ArrowLeft:'ArrowLeft',ArrowRight:'ArrowRight'}[k]||'Digit'+k;const key=shift?k.toUpperCase():k; const vk=k==='Escape'?27:k==='ArrowLeft'?37:k==='ArrowRight'?39:k==='='?187:k==='-'?189:key.toUpperCase().charCodeAt(0);for(const type of ['keyDown','keyUp'])await cmd('Input.dispatchKeyEvent',{type,key,code,windowsVirtualKeyCode:vk,nativeVirtualKeyCode:vk,modifiers:shift?8:0});}};
}




(async()=>{
 const port=await wait(()=>fs.readFileSync(path.join(profile,'DevToolsActivePort'),'utf8').trim().split(/\r?\n/)[0],'Chrome inactive');
 const targets=()=>fetch('http://127.0.0.1:'+port+'/json/list').then(r=>r.json());
 const op=await connect((await wait(async()=> (await targets()).find(t=>t.url===file),'operator target')).webSocketDebuggerUrl);
 await op.cmd('Page.enable');
 await wait(()=>op.evalx('!!document.querySelector("#launch")'),'setup');
 const switchLang=async lang=>{await op.click('.languageSwitch button[lang='+lang+']');await wait(()=>op.evalx('document.documentElement.lang==='+JSON.stringify(lang)),'language '+lang);};
 await switchLang('en'); assert.equal(await op.evalx('location.href'),file);
 await op.click('#launch');
 const proj=await connect((await wait(async()=> (await targets()).find(t=>t.type==='page'&&t.url.endsWith('#christmas-output')),'projection target')).webSocketDebuggerUrl);
 await wait(()=>op.evalx('document.body.dataset.state==="ready"'),'operator ready');
 const clickKey=k=>op.click('#playKeys [data-map-key="'+k+'"]');
 const hasKeys=keys=>op.evalx('[...'+JSON.stringify(keys)+'].every(k=>document.querySelector("#playKeys button[data-map-key="+CSS.escape(k)+"]")?.getClientRects().length)');
 const select=async scene=>{
   await op.click('[data-select-scene='+scene+']');
   await wait(()=>op.evalx('document.body.dataset.deckScene==="'+scene+'"&&document.querySelector("[data-select-scene='+scene+']").getAttribute("aria-pressed")==="true"&&!!document.querySelector("#playKeys button")'),scene+' ready');
 };
 const sceneDoc=s=>'frames.get('+JSON.stringify(s)+').contentDocument';
 const baseState=s=>'frames.get('+JSON.stringify(s)+').contentWindow.sceneBridge.quickState()';
 const probe=(s,ids)=>proj.evalx('(()=>{window.hits={}; for(const id of '+JSON.stringify(ids)+'){const n='+sceneDoc(s)+'.getElementById(id);if(n)n.addEventListener("click",()=>window.hits[id]=(window.hits[id]||0)+1)}return true})()');
 const msg=s=>proj.evalx(sceneDoc(s)+'.querySelector("#messageEnabled").checked');
 const press=async (target, key, code, vk, modifiers=0)=>{await target.cmd('Page.bringToFront');for(const type of ['keyDown','keyUp'])await target.cmd('Input.dispatchKeyEvent',{type,key,code,windowsVirtualKeyCode:vk,nativeVirtualKeyCode:vk,modifiers});};
 const label=(key)=>op.evalx('document.querySelector("#playKeys [data-map-key="+CSS.escape('+JSON.stringify(key)+')+"]").querySelector(".keyName,.name").textContent');
 const rackHints=()=>op.evalx('[...document.querySelectorAll("#rack kbd,#bellExtras kbd")].filter(n=>n.getClientRects().length&&n.textContent.trim()).length');
 await select('snow');
 assert.ok(await hasKeys(['1','8','Q','I','A','K','V'])); assert.equal(await label('V'),'Text on/off'); assert.equal(await rackHints(),0);
 const sw=await msg('snow');await op.key3('v');await wait(async()=>await msg('snow')!==sw,'snow text key');await clickKey('V');await wait(async()=>await msg('snow')===sw,'snow text click');
 await proj.key('8');await wait(async()=> (await proj.evalx(baseState('snow'))).motionMix===1,'snow projected window number bank');
 await op.key('1');await wait(async()=> (await proj.evalx(baseState('snow'))).motionMix===0,'snow operator number bank');
 await op.shot('snow');
 await select('holly');
 assert.ok(await hasKeys(['1','8','Q','I','A','K','O','N','/','V','B','C','Z']));assert.equal(await label('O'),'Shake branches');assert.equal(await rackHints(),0);
 await probe('holly',['branchKick']);
 await op.key3('o');await wait(async()=> (await proj.evalx('window.hits.branchKick'))===1,'branch key');
 await clickKey('O');await wait(async()=> (await proj.evalx('window.hits.branchKick'))===2,'branch click');
 await proj.key3('o');await wait(async()=> (await proj.evalx('window.hits.branchKick'))===3,'branch in projection');
 const h=await msg('holly');await proj.key3('v');await wait(async()=>await msg('holly')!==h,'holly text in projection');
 await clickKey('V');await wait(async()=>await msg('holly')===h,'holly text click');
 const ribbon=()=>proj.evalx('findHollyTrace(frames.get("holly").contentWindow).state().holly.ribbon');
 await op.click('[data-action=play]');await wait(()=>op.evalx('document.body.dataset.state==="live"'),'holly live');
 await op.key('8');
 await wait(async()=>await ribbon()>.8,'open wreath and ribbon for the live cue');
 const extendedRibbon=await ribbon();
 await press(op,'/','Slash',191);
 await wait(async()=>await ribbon()<extendedRibbon-.06,'Retract ribbon /');
 await sleep(650);
 const retractedRibbon=await ribbon();
 await op.key3('n');await wait(async()=>await ribbon()>retractedRibbon+.06,'Grow ribbon N');
 await op.shot('holly');
 await select('bell');
 assert.ok(await hasKeys(['1','2','3','4','5','6','7','T','W','K','G','L','N','A','D','←','→']));
 assert.equal(await rackHints(),0);
 for(const [k,i] of [['5',0],['6',1],['7',2]]){await clickKey(k);await wait(async()=>(await proj.evalx(baseState('bell'))).transitionIndex===i,'transition '+k);}
 await op.key3('t');await wait(async()=>(await proj.evalx(baseState('bell'))).transitionIndex===0,'T transition');
 const before=await proj.evalx(baseState('bell'));await op.key3('l');await wait(async()=>(await proj.evalx(baseState('bell'))).glowEnabled!==before.glowEnabled,'L glow');
 await clickKey('L');await wait(async()=>(await proj.evalx(baseState('bell'))).glowEnabled===before.glowEnabled,'L glow click');
 await clickKey('N');await wait(async()=>((await proj.evalx(baseState('bell'))).power>0)!==(before.power>0),'N bell light click');
 const cut='frames.get("bell").contentWindow.sceneBridge.state().cutaway',c=await proj.evalx(cut);
 assert.equal(await hasKeys(['C']),false);
 await op.key3('c');await proj.key3('c');assert.equal(await proj.evalx(cut),c);
 await op.click('#bellExtras [data-control=cut]');await wait(async()=>await proj.evalx(cut)!==c,'advanced cut button still clicks');
 await op.evalx('scrollTo(0,0)'); await op.shot('bell');
 const geometry=await op.evalx('(()=>{const k=document.querySelector("#playKeys"),b=k.getBoundingClientRect(),m=document.querySelector("#bellExtras").getBoundingClientRect();return {viewport:innerWidth,keys:b.width,bottom:b.bottom,settingsTop:m.top,overflows:[...k.querySelectorAll("button")].filter(n=>n.scrollHeight>n.clientHeight+2).map(n=>n.dataset.mapKey)};})()');
 assert.ok(geometry.bottom<=geometry.settingsTop); assert.deepEqual(geometry.overflows,[]);
 await op.key('Escape');await wait(()=>proj.evalx('document.querySelector("#black").hidden===false'),'blackout');
 console.log('PASS: bilingual upper cue labels, all scenes, projection/console keys, mouse-only adjustments and blackout',JSON.stringify(geometry));
})().catch(e=>{console.error(e);process.exitCode=1}).finally(()=>{chrome.kill();setTimeout(()=>process.exit(process.exitCode||0),200)});
