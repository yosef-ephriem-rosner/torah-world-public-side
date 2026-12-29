// Offline test of scripts/outreach/send_letters.gs with a fake sheet and fake mail. Run: node tests/send_letters_test.js
const fs=require('fs');const assert=require('assert');const rows=[['email','name','work','personal','approve','status'],['a@x.test','A','W','p','yes',''],['a@x.test','A','W2','p','yes',''],['b@x.test','B','W','p','no',''],['c@x.test','','W','p','yes','']];
const sent=[];let day='2';
global.Logger={log:()=>{}};global.Utilities={formatDate:(d,z,f)=>f==='u'?day:'2026-12-29'};global.LockService={getScriptLock:()=>({tryLock:()=>true})};
global.GmailApp={sendEmail:(...a)=>sent.push(a)};
global.SpreadsheetApp={flush(){},getActive:()=>({getSheetByName:n=>n==='template'?{getRange:()=>({getValues:()=>[['S {work}'],['Dear {name}, {personal}']]})}:{getDataRange:()=>({getValues:()=>rows.map(r=>r.slice())}),getRange:(r,c)=>({setValue:v=>rows[r-1][c-1]=v})}})};
eval(fs.readFileSync(__dirname+'/../scripts/outreach/send_letters.gs','utf8')+';global.send=send;global.preview=preview');
preview();assert.strictEqual(sent.length,0,'preview must not send');send();assert.strictEqual(sent.length,1,'one approved address, once');send();assert.strictEqual(sent.length,1,'no second letter');day='2';global.Utilities.formatDate=(d,z,f)=>f==='u'?day:'2027-04-22';rows[3][4]='yes';send();assert.strictEqual(sent.length,1,'nothing on Yom Tov');global.Utilities.formatDate=(d,z,f)=>f==='u'?day:'2026-12-29';rows[3][4]='no';day='6';rows[3][4]='yes';send();assert.strictEqual(sent.length,1,'nothing on Friday');console.log('send_letters: ok');
