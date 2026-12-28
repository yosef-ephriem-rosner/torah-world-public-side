const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:900,height:1150}});
const f='file:///home/user/torah-world-public-side/public/visuals/img/';
await p.setContent('');const fs=require('fs');const s=n=>fs.readFileSync('/home/user/torah-world-public-side/public/visuals/img/'+n,'utf8').replace('<svg ','<svg width=420 ');
await p.setContent('<div style="display:flex;gap:20px;align-items:start">'+s('tem-tachas.svg')+s('tem-tachas-rambam.svg')+'</div>');
await p.screenshot({path:process.argv[2]});await b.close()})()
