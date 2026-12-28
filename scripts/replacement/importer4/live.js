// live.js DIR n1 n2 n3 : opens three live leaflets (390, 1200, 390 px), prints pictures/overflow/errors, screenshots into DIR
const { chromium } = require('playwright'); const S=process.argv[2];
(async()=>{ const b=await chromium.launch(process.env.HTTPS_PROXY?{proxy:{server:process.env.HTTPS_PROXY}}:{});
for (const [w,n] of process.argv.slice(3).map((n,i)=>[i===1?1200:390,n])) { const p=await b.newPage({viewport:{width:w,height:w<500?844:900}}); const errs=[]; p.on('pageerror',e=>errs.push(e.message.slice(0,100)));
  await p.goto(`https://torah-world.yosefrosner39.workers.dev/#/read/halakhah-omek-hapshat/${n}`,{waitUntil:'networkidle',timeout:90000}); await p.waitForTimeout(2000);
  const ok=p.locator('button',{hasText:'I understand'}); if(await ok.count()){ await ok.first().click(); await p.waitForTimeout(2500); }
  await p.evaluate(async()=>{for(const i of document.querySelectorAll('img')){i.loading='eager';try{await i.decode()}catch{}}});
  console.log(w,n,JSON.stringify(await p.evaluate(()=>({imgs:[...document.querySelectorAll('img')].filter(i=>i.src.includes('/img/')&&i.naturalWidth>0).length,over:document.documentElement.scrollWidth-innerWidth,h:(document.querySelector('h1,h2')||{}).textContent}))),errs.length); await p.screenshot({path:`${S}/live-${n}.png`}); await p.close(); }
await b.close(); })();
