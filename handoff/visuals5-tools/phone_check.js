const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for(const [lang,w,sec,wk] of [['en',390,'18b','bavli-temurah'],['he',390,'23b','bavli-temurah'],['he',390,'27a','bavli-temurah'],['en',1200,'21a','bavli-temurah'],['he',390,'12','tanakh-exodus']]){
const p=await b.newPage({viewport:{width:w,height:900}});const er=[];p.on('pageerror',e=>er.push(e.message));
await p.addInitScript(l=>{try{localStorage.setItem('lang',l);localStorage.setItem('vzmode','all')}catch{}},lang);
await p.goto('http://localhost:8798/?lang='+lang+'#/read/'+wk+'/'+sec);await p.waitForTimeout(6000);
const n=await p.evaluate(async([k,s])=>{const L=await Object.values({v:window.Visuals||window.VZ||null}).filter(Boolean)[0]?.list?.(k,s);return [document.documentElement.lang,!!document.getElementById('vzbox'),location.hash,L&&L.length]},[wk,sec]);
console.log(lang,w,sec,n,er);
const bs=await p.$$('#vzbox .vzrow');if(!bs.length)continue;await p.evaluate(()=>document.getElementById('vzbox').open=true);
for(let i=0;i<bs.length;i++){await p.evaluate(i=>document.querySelectorAll('#vzbox .vzrow')[i].click(),i);await p.waitForTimeout(600);
const m=await p.evaluate(()=>{const d=document.getElementById('vzdlg'),b=d.querySelector('.vzbody');const o=[...d.querySelectorAll('.vztw')].filter(x=>x.scrollWidth>x.clientWidth+2).length;const r=[b.scrollWidth-b.clientWidth,o,d.querySelector('h2').textContent];d.style.maxHeight='none';d.style.height='auto';b.style.maxHeight='none';b.style.overflow='visible';d.style.position='absolute';return r});
console.log(m);if(i==(sec=='18b'||sec=='12'?1:0)){await p.setViewportSize({width:w,height:4200});await p.screenshot({path:`p-${sec}.png`})}
await p.setViewportSize({width:w,height:900});await p.evaluate(()=>{const d=document.getElementById('vzdlg');d.close();d.removeAttribute('style')});await p.waitForTimeout(400)}
}await b.close()})()
