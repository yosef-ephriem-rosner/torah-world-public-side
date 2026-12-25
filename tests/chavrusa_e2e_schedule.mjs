// Browser test of the chavrusa finder. First: node tests/chavrusa_harness.mjs 8797 . Then: node <this file> (needs playwright; SHOTS=<dir> for the pictures)
import { createRequire } from 'node:module'; const { chromium } = createRequire(import.meta.url)('playwright');
const B='http://localhost:8797', S=(process.env.SHOTS||'/tmp')+'/', ok=(n,v)=>console.log(v?'ok  ':'FAIL',n);
const br=await chromium.launch({args:['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']});
const R=Math.random().toString(36).slice(2,6);
const mk=async(name,o={})=>{const c=await br.newContext({viewport:{width:o.w||1100,height:900},permissions:['microphone'],timezoneId:o.tz||'Asia/Jerusalem',acceptDownloads:true}); if(o.he)await c.addInitScript(()=>localStorage.lang='he'); const p=await c.newPage(); p.on('pageerror',e=>console.log(name,'PAGEERROR',e.message)); p.on('dialog',d=>d.accept('test'));await p.goto(B+'/'+(o.to||'#/chavrusa'));p.nm=name+R;return p;};
const reg=async p=>{await p.waitForSelector('#an');await p.fill('#an',p.nm);await p.fill('#ap','secret12');await p.click('#areg');await p.waitForFunction(()=>!!ME,null,{timeout:9000});};
const a=await mk('Levi',{he:1}),b=await mk('Yehuda',{tz:'America/New_York'});
for(const [p,rows] of [[a,[['20:00','22:00']]],[b,[['12:30','15:00']]]]){await p.click('#chli');await reg(p);await p.waitForSelector('#chps');await p.locator('[name=pcat][value=gemara]').check({force:true});await p.locator('[name=plang][value=he]').check({force:true});await p.locator('[name=pg][value=m]').check({force:true});await p.locator('.avrow input[type=time]').nth(0).fill(rows[0][0]);await p.locator('.avrow input[type=time]').nth(1).fill(rows[0][1]);await p.fill('#chab','בבא מציעא <i>בעיון</i>');await p.locator('#chprof [data-adult]').check();await p.click('#chps');await p.waitForSelector('#chppl h3');}
await a.reload();await a.waitForSelector('#chppl .chsess button',{timeout:9000});const t=await a.textContent('#chppl .chsess');ok('match shows shared time across time zones: '+t.replace(/\s+/g,' ').slice(0,200),/20:00/.test(t));
await a.screenshot({path:S+'chav4.png',fullPage:true});
await a.click('#chppl .chsess button');await a.waitForSelector('#pgo');await a.fill('#pm','נלמד יחד?');await a.click('#pgo');await a.waitForSelector('#chl .chsess');
await b.reload();await b.waitForSelector('#chl [data-ok]',{timeout:9000});ok('number on the menu',await b.evaluate(()=>document.querySelector('nav a[href="#/chavrusa"]').dataset.n)==='1');await b.click('#chl [data-ok]');await b.waitForSelector('#chl [data-in]');const bt=await b.textContent('#chl');ok('accepted, weekly, in own clock: '+bt.replace(/\s+/g,' ').slice(0,160),/1:00|13:00/.test(bt)&&/every week/.test(bt));
const [dl]=await Promise.all([b.waitForEvent('download'),b.click('#chl [data-ics]')]);const fs=await import('node:fs');const ic=fs.readFileSync(await dl.path(),'utf8');ok('calendar file: '+ic.match(/DTSTART.*/)[0]+' '+(ic.match(/RRULE.*/)||[''])[0],/FREQ=WEEKLY/.test(ic));
// other time goes back for approval
await b.click('#chl [data-time]');await b.waitForSelector('#pt');const d=new Date(Date.now()+4*864e5);await b.fill('#pt',d.toISOString().slice(0,10)+'T19:15');await b.click('#pgo');await a.reload();await a.waitForSelector('#chl [data-ok]',{timeout:9000});ok('new time needs approval',true);
// invitation link, third person joins, fourth is refused
await a.click('#chinv');await a.waitForSelector('#chinvout input');const u=await a.inputValue('#chinvout input');const c=await mk('Naftali',{to:u.split('/').slice(3).join('/'),w:390});await c.waitForSelector('#chj');await c.click('#chj');await reg(c);await a.click('#chinvout [data-e]');
const st=p=>p.waitForSelector('.rst.on',{timeout:40000}).then(()=>true).catch(()=>false);const [x,y]=await Promise.all([st(a),st(c)]);ok('friend joins with link and call connects',x&&y);
if(!(x&&y)){console.log(await c.evaluate(()=>location.hash+' '+document.querySelector('#toast').textContent+' '+(document.querySelector('#chdock')||{}).textContent));}
const e=await b.evaluate(async code=>{const r=await fetch('/api/chav/join',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({code})});return r.status},u.split('/').pop());ok('second use of the link refused '+e,e===409);
const id=await a.evaluate(()=>CHAV.ROOM.id);const s=await b.evaluate(async id=>[(await fetch('/api/chav/room/'+id)).status,(await fetch('/api/chav/session/'+id,{method:'POST',body:'{"act":"off"}'})).status],id);ok('outsider cannot read or change the room '+s,s.every(v=>v===404));
const no=await (await br.newContext()).newPage();await no.goto(B);const n=await no.evaluate(async id=>(await fetch('/api/chav/room/'+id)).status,id);ok('not logged in: '+n,n===401);
await c.screenshot({path:S+'chav5.png'});
await a.evaluate(()=>ROOM_LEAVE=CHAV.ROOM.leave());await b.reload();await b.waitForSelector('#chl [data-block]');await b.locator('#chl [data-block]').first().click();await b.waitForTimeout(1200);await b.reload();await b.waitForSelector('#chppl h3');await b.waitForTimeout(500);ok('blocked person is gone',!(await b.textContent('#chppl')).includes('Levi'));
await br.close();
