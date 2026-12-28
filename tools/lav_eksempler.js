// Laver Sjaellandske-embed.txt, Sjaellandske-embed-redigerbar.txt og Sjaellandske.svg ud fra appen.  Kør: node tools/lav_eksempler.js
const fs=require('fs'),path=require('path');let pw;try{pw=require('playwright')}catch{pw=require('/opt/node22/lib/node_modules/playwright')}
(async()=>{const b=await pw.chromium.launch(),p=await b.newPage(),R=path.resolve(__dirname,'..');await p.goto('file://'+R+'/Kortvaerk-Sjaellandske.html');await p.waitForSelector('html[data-klar]');
await p.fill('#find','Algade Vordingborg');await p.locator('#hits li').first().click();
await p.evaluate(()=>{Object.assign(s,{title:'Eksempel: Algade i Vordingborg',tag:'Tekst ved markøren',note:'Eksempel på kortgrafik',m:s.road.at});s.mini.on=true;commit();sync()});
await p.click('#export');for(const[i,n]of[[0,'Sjaellandske-embed.txt'],[2,'Sjaellandske-embed-redigerbar.txt']]){await p.locator('#format').evaluate((e,i)=>{e.selectedIndex=i;e.dispatchEvent(new Event('change'))},i);await p.waitForFunction(()=>!$('copy').disabled);const k=await p.inputValue('#code');fs.writeFileSync(R+'/'+n,k);if(!i)fs.writeFileSync(R+'/Sjaellandske.svg',k);console.log(n,Math.ceil(Buffer.byteLength(k)/1024)+' kB')}
await b.close()})()
