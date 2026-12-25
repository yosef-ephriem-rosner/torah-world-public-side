// Browser test of the chavrusa finder. First: node tests/chavrusa_harness.mjs 8797 . Then: node <this file> (needs playwright; SHOTS=<dir> for the pictures)
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright');
const B='http://localhost:8797', S=(process.env.SHOTS||'/tmp')+'/', ok=(n,v)=>console.log(v?'ok  ':'FAIL',n);
const br=await chromium.launch({args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream','--disable-features=WebRtcHideLocalIpsWithMdns']});
const mk=async(name,o={})=>{const c=await br.newContext({viewport:{width:o.w||1200,height:o.h||900},permissions:['microphone','camera','clipboard-write','clipboard-read'],timezoneId:o.tz||'Asia/Jerusalem'}); if(o.he)await c.addInitScript(()=>localStorage.lang='he'); const p=await c.newPage(); p.on('pageerror',e=>console.log(name,'PAGEERROR',e.message)); p.on('console',m=>{if(m.type()==='error'&&!/Failed to load/.test(m.text()))console.log(name,'console',m.text().slice(0,200))}); p.on('dialog',d=>d.accept('test'));
 await p.goto(B+'/#/read/bavli-berakhot/2a'); await p.waitForSelector('#chbtn',{timeout:30000}); const r=await p.evaluate(async n=>{const r=await fetch('/api/register',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({name:n,pin:'secret12',level:'avreich'})});await loadMe();return r.status},name); ok('register '+name,r===200); return p;};
const [a,b,f]=await Promise.all([mk('Reuven'),mk('Shimon',{tz:'America/New_York',w:390,h:800}),mk('Leah')]);
// instant match: man/woman never meet, two men do
const go=async(p,g)=>{await p.evaluate(()=>location.hash='#/chavrusa');await p.waitForSelector('#chgo');await p.waitForSelector('#chprof *');const b=p.locator('#chnow');await b.locator(`[name=ng][value=${g}]`).check({force:true});await b.locator('[data-adult]').check();await p.click('#chgo');};
await a.evaluate(()=>location.hash='#/chavrusa');await a.waitForSelector('#chprof *');await a.waitForTimeout(500);await a.screenshot({path:S+'chav1.png',fullPage:true});
await go(a,'m');await a.waitForSelector('#dstop');await go(f,'f');await f.waitForSelector('#dstop');await f.waitForTimeout(6500);ok('woman not matched with man',!(await f.$('#modal [data-y]')));
await a.evaluate(()=>location.hash='#/read/bavli-berakhot/2b');await go(b,'m');
await Promise.all([a.waitForSelector('#modal [data-y]',{timeout:15000}),b.waitForSelector('#modal [data-y]',{timeout:15000})]);ok('two men matched',true);
await a.click('#modal [data-y]');await b.click('#modal [data-y]');
const st=p=>p.waitForSelector('.rst.on',{timeout:30000}).then(()=>true).catch(()=>false);const [x,y]=await Promise.all([st(a),st(b)]);ok('call connected both sides',x&&y);
const audio=p=>p.evaluate(async()=>{await new Promise(r=>setTimeout(r,1500));let n=0;(await CHAV.ROOM.pc.getStats()).forEach(s=>{if(s.type==='inbound-rtp'&&s.kind==='audio')n+=s.bytesReceived});return n});
const [aa,ab]=await Promise.all([audio(a),audio(b)]);ok('sound arrives both ways '+aa+' '+ab,aa>2000&&ab>2000);
await a.evaluate(()=>location.hash='#/read/bavli-berakhot/3a');await b.waitForFunction(()=>location.hash==='#/read/bavli-berakhot/3a',{timeout:9000}).then(()=>ok('page turn reaches other',true)).catch(()=>ok('page turn reaches other',false));
await b.evaluate(()=>location.hash='#/read/bavli-berakhot/3b');await a.waitForFunction(()=>location.hash==='#/read/bavli-berakhot/3b',{timeout:9000}).then(()=>ok('page turn reaches back',true)).catch(()=>ok('page turn reaches back',false));
await a.waitForSelector('.sg[data-idx="2"] .w');await b.waitForSelector('.sg[data-idx="2"]');await a.waitForTimeout(1500);await a.locator('.sg[data-idx="2"] .w').first().click({force:true});await b.waitForSelector('.sg.chpt[data-idx="2"]',{timeout:9000}).then(()=>ok('pressed line shows on other',true)).catch(()=>ok('pressed line shows on other',false));
await a.click('#rbarc [data-a=cam]');await b.waitForFunction(()=>{const v=document.querySelector('#rvid');return v&&!v.classList.contains('off')&&v.videoWidth>0},{timeout:9000}).then(()=>ok('camera arrives',true)).catch(()=>ok('camera arrives',false));
await a.click('#rbarc [data-a=chat]');await a.fill('#rin','שלום <b>x</b>');await a.click('#rform button');await b.waitForFunction(()=>/\(1\)/.test(document.querySelector('[data-a=chat]').textContent),{timeout:12000}).then(()=>ok('message counted',true)).catch(()=>ok('message counted',false));
await b.click('#rbarc [data-a=chat]');ok('message shown as plain text',(await b.textContent('#rlog')).includes('<b>x</b>'));
await a.screenshot({path:S+'chav2.png'});await b.screenshot({path:S+'chav3.png'});
await a.click('#rbarc [data-a=leave]');await b.waitForFunction(()=>!document.querySelector('.rst.on'),{timeout:12000}).then(()=>ok('other sees leaving',true)).catch(()=>ok('other sees leaving',false));
// comes back into the same room
await a.evaluate(()=>{location.hash='#/chavrusa'});await a.waitForSelector('#chl [data-in]',{timeout:15000});await a.click('#chl [data-in]');const [x2,y2]=await Promise.all([st(a),st(b)]);ok('re-enter connects again',x2&&y2);
await a.click('#rbarc [data-a=leave]');await b.click('#rbarc [data-a=leave]');
await br.close();
