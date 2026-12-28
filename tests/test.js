// Test af fase 1 i en rigtig browser.  Kør: npm i playwright && node tests/test.js [mappe til skærmbilleder]
const path=require('path'),fs=require('fs');let pw;try{pw=require('playwright')}catch{pw=require('/opt/node22/lib/node_modules/playwright')}
const {chromium}=pw,UD=process.argv[2]||path.join(require('os').tmpdir(),'kortvaerk-test'),APP='file://'+path.resolve(__dirname,'../index.html');
fs.mkdirSync(UD,{recursive:true});const MINI=!!process.env.MINI;let ok=0,fejl=[];const t=(n,v,x='')=>{v?ok++:fejl.push(n);console.log((v?'  ok   ':'  FEJL ')+n+(x!==''?'  ['+x+']':''))},f=n=>path.join(UD,n);
// Uafhængige koordinater: fredede bygninger (en.wikipedia.org, Listed buildings in ... Municipality). Punktet er bygningen, ikke vejen.
const STEDER={Slagelse:[['Rosengade',55.4036056,11.35389],['Algade',55.3281861,11.1398111],['Algade',55.253883,11.292839],['Havnevej',55.2540889,11.2921361]],
'Sorø':[['Storgade',55.433419,11.556564],['Alstedvej',55.404428,11.664639],['Alstedvej',55.404650,11.665881]],
'Næstved':[['Møllegade',55.2308778,11.7545028],['Kompagnistræde',55.2291472,11.7578944],['Riddergade',55.2292389,11.7599028],['Brogade',55.2309528,11.7549944]],
Faxe:[['Nørregade',55.2608167,12.1177972],['Blåbækvej',55.237811,12.116744],['Kildevej',55.305781,12.209253]],
Vordingborg:[['Grønnegade',55.1233417,12.0425472],['Adelgade',55.1224667,12.0433083],['Storegade',54.9848861,12.2849528],['Storegade',54.9827278,12.2833111]]};
(async()=>{
const b=await chromium.launch(),net=[],js=[];
const ny=async(o={},url=APP)=>{let c=await b.newContext({viewport:{width:1280,height:1000},acceptDownloads:true,offline:true,...o}),p=await c.newPage();p.on('pageerror',e=>js.push(e.message));p.on('console',m=>m.type()==='error'&&js.push(m.text()));p.on('request',r=>/^(file|blob|data|about):/.test(r.url())||net.push(r.url()));await p.goto(url);return p};
const klar=p=>p.waitForSelector('html[data-klar]'),se=(p,lon,lat,u)=>p.evaluate(([a,b,u])=>{let[x,y]=PROJ.frem([a,b]);setV(x,y,u);show();commit()},[lon,lat,u]),S=p=>p.evaluate(()=>JSON.parse(JSON.stringify(s)));
const vaelg=async(p,q,i=0)=>{await p.fill('#find',q);await p.locator('#hits li').nth(i).click()};
const klik=async(p,x,y)=>{let r=await p.evaluate(([x,y])=>{let r=paper.getBoundingClientRect();return[r.left+(x+34)*r.width/1408,r.top+(y+topY)*r.width/1408]},[x,y]);await p.mouse.click(...r);return r};
const traek=async(p,a,b)=>{let q=await p.evaluate(v=>{let r=paper.getBoundingClientRect(),k=r.width/1408;return v.map(([x,y])=>[r.left+(x+34)*k,r.top+(y+topY)*k])},[a,b]);await p.mouse.move(...q[0]);await p.mouse.down();for(let i=1;i<=6;i++)await p.mouse.move(q[0][0]+(q[1][0]-q[0][0])*i/6,q[0][1]+(q[1][1]-q[0][1])*i/6);await p.mouse.up();await p.waitForTimeout(60)};

console.log('\nStart');let t0=Date.now(),p=await ny();await klar(p);t('indlæses på under 2 s',Date.now()-t0<2000,Date.now()-t0+' ms');
let s0=await S(p);t('starter uden fremhævning, markør og tekster',!s0.road&&!s0.m&&!s0.title&&!s0.legend&&!s0.tag&&!s0.note);
let kode=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8').replace(/(id="(?:kortdata|minidata|adresser)"[^>]*>)[^<]*/g,'$1');
t('navnet er Kort-værksted',await p.title()==='Kort-værksted'&&/Kort-værksted/.test(await p.textContent('header strong')));t('version står nederst',/^Udviklet af RH - version \d+\.\d+$/.test(await p.textContent('#version')),await p.textContent('#version'));t('standardkredit',s0.kredit==='Grafik: Robert Hendel');
t('alt fiktivt er fjernet',!/fiktiv|fjordby|demo|brogade lukker|landscape|minor=/i.test(kode));t('ingen eksterne adresser i koden',!/https?:\/\/(?!www\.w3\.org\/2000\/svg)/.test(kode));
await p.screenshot({path:f('start.png')});const tænd=async()=>{if(MINI){await p.check('[data-m=on]');await p.waitForTimeout(520)}};let ren0=s0;await tænd();s0=await S(p);

console.log('\n1 Præcision');
let proj=await p.evaluate(()=>{let m=0;for(let a=10.9;a<12.7;a+=.17)for(let b=54.8;b<55.6;b+=.07){let q=PROJ.frem(PROJ.tilbage(PROJ.frem([a,b]))),r=PROJ.frem([a,b]);m=Math.max(m,Math.hypot(q[0]-r[0],q[1]-r[1]))}return[m,PROJ.frem([11,55.4]),PROJ.frem([12.5,54.95])]});
t('projektionen kan regnes frem og tilbage',proj[0]<.1,proj[0].toFixed(3)+' m');fs.writeFileSync(f('proj.json'),JSON.stringify(proj));
let maxA=0;for(let[k,l]of Object.entries(STEDER))for(let[n,la,lo]of l){let r=await p.evaluate(([n,la,lo])=>{let q=PROJ.frem([lo,la]),g=findVej(n,[lo,la],500);return[g<0?999:afstandTil(g,q)[0],D.meta.kommuner[kommuneVed(...q)]]},[n,la,lo]);maxA=Math.max(maxA,r[0]);t(k+': '+n+' ved bygningens koordinat',r[0]<100&&r[1]===k,r[0].toFixed(0)+' m, '+r[1])}
console.log('  største afstand bygning-vejmidte:',maxA.toFixed(0),'m');

console.log('\n3 Stikprøver');
for(let[n,...v]of[['e20-korsoer',11.12,55.34,12],['e47-faroe',11.97,54.955,14],['bymidte-slagelse',11.353,55.403,1],['landsby-glumsoe',11.695,55.354,3],['landsby-dianalund',11.49,55.53,3],['haslev',11.965,55.325,4],['nyord',12.21,55.03,3],['omoe',11.16,55.16,5],['agersoe',11.2,55.21,6],['moens-klint',12.5,54.97,8]]){await se(p,...v);await p.locator('#paper').screenshot({path:f('stik-'+n+'.png')})}
let sam=await p.evaluate(()=>{ // hænger E20 og E47 sammen? største spring mellem endepunkter, der ikke mødes ved kanten
let ud={};for(let n of['E20','E47']){let ends=new Map;D.nr.forEach((x,i)=>{if(!D.navne[x].split(';').includes(n)||D.kl[i]>4)return;let{fra,xy}=D.L;for(let j of[fra[i],fra[i+1]-1]){let k=xy[2*j]+','+xy[2*j+1];ends.set(k,(ends.get(k)||0)+1)}});
let l=[...ends].filter(([,v])=>v===1).map(([k])=>k.split(',').map(Number)),alle=[];D.kl.forEach((k,i)=>{if(k<10||k>11&&k<14)alle.push(i)});let los=0;for(let[x,y]of l){if(x<area[0]+60||x>area[2]-60||y<area[1]+60||y>area[3]-60)continue;let min=1/0;for(let i of alle){if(!rammer(D.L.box,i,[x-2,y-2,x+2,y+2]))continue;let[d]=afstand(i,x,y);let{fra,xy}=D.L,e=[fra[i],fra[i+1]-1].some(j=>xy[2*j]===x&&xy[2*j+1]===y),en=Array.from({length:fra[i+1]-fra[i]},(_,j)=>fra[i]+j).filter(j=>xy[2*j]===x&&xy[2*j+1]===y).length;if(en&&!(e&&D.navne[D.nr[i]].split(';').includes(n)))min=0}if(min)los++}ud[n]=los}return ud});
t('E20 og E47 har ingen løse ender inde på kortet',!sam.E20&&!sam.E47,JSON.stringify(sam));

console.log('\n4 Søgning');
let hits=async q=>{await p.fill('#find',q);return p.$$eval('#hits li',l=>l.map(x=>x.innerText.replace(/\n/g,' | ')))};
for(let[q,m]of[['sorø',/^Sorø \| By/],['soro',/^Sorø \| By/],['naestved',/^Næstved \| By/],['Præstø',/^Præstø \| By/],['faergegaardsvej',/^Færgegaardsvej/],['ågade',/^Ågade/],['e47',/^E47/],['rute 22',/^Rute 22/],['Skolevej Præstø',/^Skolevej \| Vej · Præstø/]]){let h=await hits(q);t('søg "'+q+'"',m.test(h[0]),h[0])}
let h=await hits('Skolevej'),ens=h.filter(x=>x.startsWith('Skolevej |'));t('samme vejnavn vises med hvert sit sted',ens.length>5&&new Set(ens).size===ens.length,ens.length+' x Skolevej');
t('ukendt navn giver besked',/Ingen by, vej eller adresse/.test((await hits('qqqzzz'))[0]));
await p.fill('#find','Algade');await p.keyboard.press('ArrowDown');await p.keyboard.press('Enter');t('valg med tastatur',(await S(p)).road?.n==='Algade');

console.log('\n5 Funktioner');
await vaelg(p,'Algade Vordingborg');let km=await p.evaluate(()=>{let g=opslag(s.road.n,s.road.at),k=new Set(vejlinjer().map(i=>D.gr[i]-1));return[k.size,hvor(g),D.grupper.filter(x=>D.navne[x[0]]==='Algade').length]});
t('kun den valgte Algade fremhæves',km[0]===1&&km[2]>2&&/Vordingborg/.test(km[1]),km.join('; '));t('forklaring udfyldes',(await S(p)).legend==='Den markerede vej er Algade');
for(let[k,v]of[['title','Øvelse: Algade <er> "lukket"'],['tag','Æblegård & Søn'],['note','Placeringen er omtrentlig']])await p.fill('[data-s='+k+']',v);await p.keyboard.press('Tab');
await klik(p,500,560);let s1=await S(p);t('klik placerer markør',!!s1.m);
await traek(p,[900,860],[700,700]);let s2=await S(p);t('træk panorerer uden at flytte markøren',s2.view.c+''!==s1.view.c+''&&s2.m+''===s1.m+'');
let geo1=await p.evaluate(()=>ll2k(s.m)),af=await p.evaluate(()=>{let a=k2ll(ll2k(s.m)),p=PROJ.frem(a),q=PROJ.frem(s.m);return Math.hypot(p[0]-q[0],p[1]-q[1])});t('markøren ligger fast geografisk',af<.2,af.toFixed(3)+' m');
await p.locator('#paper').evaluate(e=>e.scrollIntoView());await p.mouse.move(700,400);await p.mouse.wheel(0,-240);await p.waitForTimeout(700);t('zoom med musehjul',(await S(p)).view.u<s2.view.u);await p.click('#ud');await p.click('#ind');
let m0=await p.evaluate(()=>ll2k(s.m));await traek(p,m0,[m0[0]+60,m0[1]+40]);t('markør kan trækkes',(await S(p)).m+''!==s1.m+'');
let bo=await p.evaluate(()=>[bx+bw/2,by]);await traek(p,bo,[bo[0]+90,bo[1]-120]);let s3=await S(p);t('tekstboks kan trækkes',s3.b+''!==s1.b+'');
let la=await p.evaluate(()=>{let l=labs.find(l=>l.i==null&&l.x>200&&l.x<1000&&l.y>300);return[l.x,l.y,vejnavn(l.g)]});await traek(p,la,[la[0]+50,la[1]+60]);let s4=await S(p);t('vejnavn kan flyttes',s4.labels.length===1&&s4.labels[0].n===la[2],la[2]);
let antal=(await S(p)).labels.length;await p.click('#undo');t('fortryd: ét træk er ét trin',(await S(p)).labels.length===antal-1&&(await S(p)).b+''===s3.b+'');await p.click('#redo');t('gentag',JSON.stringify(await S(p))===JSON.stringify(s4));
await p.keyboard.press('Control+z');await p.keyboard.press('Control+Shift+z');t('fortryd/gentag med tastatur',JSON.stringify(await S(p))===JSON.stringify(s4));
await p.selectOption('[data-s=color]','#0064af');await p.selectOption('[data-s=icon]','Bil');await p.uncheck('[data-s=names]');await p.uncheck('[data-s=borders]');let g5=await p.evaluate(()=>draw());t('farve, symbol, navne og grænser slår igennem',g5.includes('#0064af')&&!g5.includes('stroke-dasharray="26 16"')&&!g5.includes('Voldgade'));
await p.check('[data-s=names]');await p.check('[data-s=borders]');
let ren=Object.keys(await S(p)).sort().join();t('tilstanden forurenes ikke af andre felter',ren===Object.keys(s0).sort().join());
await p.click('#trace');await klik(p,400,400);await klik(p,600,450);await klik(p,700,600);await p.screenshot({path:f('tegn.png')});await p.click('#fjernpunkt');let s6=await S(p);t('tegn strækning og fjern punkt',s6.road.t==='egen'&&s6.points.length===2);await p.click('#undo');t('fortryd bringer punktet tilbage',(await S(p)).points.length===3);await p.click('#trace');
await p.click('#fjernvej');await se(p,11.7605,55.2297,.8);let pt=await p.evaluate(()=>{let g=findVej('Østergade',[11.7605,55.2297],900),{q}=midt(g);return tilKort(q)});await p.click('#pick');await klik(p,...pt);t('klik på vej fremhæver den',(await S(p)).road?.n==='Østergade');
await p.focus('#paper');let v0=(await S(p)).view;await p.keyboard.press('ArrowRight');await p.keyboard.press('-');t('kortet kan styres med tastatur',(await S(p)).view.c+''!==v0.c+'');
let ov=await p.evaluate(()=>{let n=[];for(let u of[60,20,8,4,2.5,1.2,.6]){setV(...PROJ.frem([11.7605,55.2297]),u);show();let el=[...paper.querySelectorAll('[data-l=over] text')].filter(e=>e.getAttribute('paint-order')),navn=el.map(e=>e.textContent),b=el.map(e=>{let r=e.getBBox(),m=e.getCTM(),q=[[r.x+2,r.y+r.height*.25],[r.x+r.width-2,r.y+r.height*.25],[r.x+r.width-2,r.y+r.height*.8],[r.x+2,r.y+r.height*.8]].map(([x,y])=>[m.a*x+m.c*y+m.e,m.b*x+m.d*y+m.f]);return q.map((v,i)=>v)});
let sep=(A,B)=>[A,B].some(P=>P.some((p,i)=>{let q=P[(i+1)%4],n=[q[1]-p[1],p[0]-q[0]],d=Q=>Q.map(v=>v[0]*n[0]+v[1]*n[1]),a=d(A),b=d(B);return Math.max(...a)<Math.min(...b)||Math.max(...b)<Math.min(...a)}));for(let i=0;i<b.length;i++)for(let j=0;j<i;j++)if(!sep(b[i],b[j]))n.push(u+':'+navn[i]+'/'+navn[j])}return n});t('ingen navne overlapper',ov.length===0,ov.slice(0,8).join(', '));
let ms=await p.evaluate(()=>{let a=[];for(let u of[86,40,20,12,8,5,3,1.5,.7]){setV(...PROJ.frem([11.7605,55.2297]),u);let t=performance.now();vist=null;show();a.push([u,Math.round(performance.now()-t)])}return a});t('fuld optegning under 120 ms',ms.every(x=>x[1]<120),ms.map(x=>x.join(':')).join(' '));
let fps=await p.evaluate(async()=>{setV(...PROJ.frem([11.76,55.23]),20);show();let v={...V},t=performance.now(),n=0,max=0,l=t;for(let i=0;i<60;i++){setV(v.x+i*150,v.y+i*60,v.u);glid();await new Promise(requestAnimationFrame);let q=performance.now();max=Math.max(max,q-l);l=q;n++}return[Math.round(n*1000/(performance.now()-t)),Math.round(max)]});t('panorering er flydende',fps[0]>25,fps[0]+' billeder/s, længste '+fps[1]+' ms');

console.log('\n5-8 Eksport');
await p.click('#reset');t('nulstil',JSON.stringify(await S(p))===JSON.stringify(ren0));await tænd();
await vaelg(p,'Algade Vordingborg');await p.fill('[data-s=title]','Øvelse: Algade <er> "lukket"');await p.fill('[data-s=tag]','Æblegård & Søn');await p.fill('[data-s=note]','Placeringen er omtrentlig');await p.selectOption('[data-s=icon]','Advarsel');await klik(p,500,560);
la=await p.evaluate(()=>{let l=labs.find(l=>l.x>200&&l.x<1000&&l.y>300);return[l.x,l.y]});await traek(p,la,[la[0]+50,la[1]+60]);
let foer=await S(p);for(let k of['svg','png','pdf','html','json']){let[d]=await Promise.all([p.waitForEvent('download'),p.click('[data-gem='+k+']')]);await d.saveAs(f('eksport.'+k));let z=fs.statSync(f('eksport.'+k)).size;t('gem '+k,z>400,Math.round(z/1024)+' kB')}
let svg=fs.readFileSync(f('eksport.svg'),'utf8');t('SVG er gyldig, uden script, id og håndtag',await p.evaluate(x=>!new DOMParser().parseFromString(x,'image/svg+xml').querySelector('parsererror'),svg)&&!/<script|\sid=|data-|cursor/.test(svg));t('SVG har kildeangivelse',svg.includes('© OpenStreetMap-bidragydere'));t('forhåndsvisning og eksport har samme navne',await p.evaluate(x=>{let a=d=>[...d.querySelectorAll('text')].map(e=>e.textContent+e.getAttribute('x')).sort().join();return a(paper)===a(new DOMParser().parseFromString(x,'image/svg+xml'))},svg));
await p.screenshot({path:f('faerdig.png'),fullPage:true});
let koder=[];await p.click('#export');for(let i=0;i<3;i++){await p.locator('#format').evaluate((e,i)=>{e.selectedIndex=i;e.dispatchEvent(new Event('change'))},i);await p.waitForFunction(()=>!$('copy').disabled);koder.push(await p.inputValue('#code'));console.log('       '+await p.textContent('#info'))}await p.click('#close');
let kr=await p.evaluate(()=>{let g=s.kredit,a=draw();s.kredit='Sjællandske Medier';let b=draw();s.kredit='  ';let c=draw();s.kredit=g;let q=t=>[...new DOMParser().parseFromString(t,'image/svg+xml').querySelectorAll('.kv-kilde,.kv-kredit')].map(e=>e.textContent+e.getAttribute('font-size')).join('|');return[q(a),q(b),q(c),tjek({...s,kredit:undefined}).kredit]});t('kredit kan ændres og slås fra, kilden bliver stående',kr.join(' / ')==='© OpenStreetMap-bidragydere13|Grafik: Robert Hendel16 / © OpenStreetMap-bidragydere13|Sjællandske Medier16 / © OpenStreetMap-bidragydere13 / Kortværk',kr.join(' / '));
t('statisk kode højst 200 kB',koder[0].length<2e5&&koder[1].length<2e5);
fs.writeFileSync(f('side.html'),'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><body style="max-width:800px;margin:auto"><h1>Artikel</h1>'+koder[0]+'<p>Tekst</p>'+koder[1]+koder[0]);
let q=await ny({javaScriptEnabled:false,viewport:{width:800,height:1000}},'file://'+f('side.html'));await q.waitForTimeout(400);await q.screenshot({path:f('side.png'),fullPage:true});let bb=await q.locator('iframe').boundingBox();t('statisk kode vises uden JavaScript',bb.height>600,Math.round(bb.width)+' x '+Math.round(bb.height));
fs.writeFileSync(f('red.html'),'<!doctype html><meta charset="utf-8"><body style="margin:0">'+koder[2]);let r=await ny({viewport:{width:1100,height:1100}},'file://'+f('red.html')),fr=await(await r.waitForSelector('iframe')).contentFrame();await fr.waitForSelector('html[data-klar]');await r.waitForTimeout(300);
let sr=await fr.evaluate(()=>JSON.parse(JSON.stringify(s)));t('redigerbar iframe bevarer alt',JSON.stringify({...sr,view:0})===JSON.stringify({...foer,view:0})&&Math.abs(sr.view.u-foer.view.u)<.01);
t('redigerbar iframe viser vej og flyttet navn',await fr.evaluate(()=>vejlinjer().length>0&&labs.some(l=>l.i===0)));t('redigerbar iframe har kun udsnittet',await fr.evaluate(()=>D.L.n)<await p.evaluate(()=>D.L.n)/5,Math.round(koder[2].length/1024)+' kB');
await fr.click('#ud');await fr.fill('[data-s=title]','Ændret');let[dp]=await Promise.all([r.waitForEvent('download'),fr.click('[data-gem=pdf]')]);await dp.saveAs(f('fra-iframe.pdf'));t('PDF virker i den redigerbare iframe',fs.statSync(f('fra-iframe.pdf')).size>5000);
await fr.click('#export');await fr.locator('#format').evaluate(e=>{e.selectedIndex=2;e.dispatchEvent(new Event('change'))});await fr.waitForFunction(()=>!$('copy').disabled);t('iframen kan selv eksportere igen',(await fr.inputValue('#code')).includes('Ændret'));await fr.click('#close');await r.screenshot({path:f('red.png')});

console.log('\n6 Projektfil');
let p2=await ny();await klar(p2);await p2.setInputFiles('#file',f('eksport.json'));await p2.waitForFunction(()=>s.title);t('projektfil bevarer alt',JSON.stringify(await S(p2))===JSON.stringify(foer));
t('genåbnet projekt tegner præcis samme kort',await p2.evaluate(()=>draw())===svg);
let gl={title:'Brogade',legend:'',tag:'',icon:'Bil',color:'#f58b1b',names:true,note:'',road:'0',points:[],m:[702,567],b:[67,-117],labels:[[1,2]]};
for(let[n,x,m]of[['gammelt',JSON.stringify(gl),/opdigtede kort/],['ukendt','{"a":1}',/ikke et Kort-værksted-projekt/],['ødelagt','{',/kan ikke læses/]]){fs.writeFileSync(f('x.json'),x);await p2.setInputFiles('#file',f('x.json'));await p2.waitForTimeout(80);t(n+' projekt afvises med besked',m.test(await p2.textContent('#msg'))&&(await S(p2)).title===foer.title)}
fs.writeFileSync(f('x.json'),JSON.stringify({format:'kortvaerk-projekt',version:1,data:{...foer,color:'"><script>alert(1)</script>',icon:'constructor'}}));await p2.setInputFiles('#file',f('x.json'));await p2.waitForTimeout(80);let sx=await S(p2);t('skadelige værdier i projektfil renses',sx.color==='#f58b1b'&&sx.icon==='Punkt');

console.log('\n9-10 Skærmstørrelser');
for(let w of[375,768,1280]){let m=await ny({viewport:{width:w,height:812},hasTouch:w<800,isMobile:w<800});await klar(m);await vaelg(m,'Algade Vordingborg');await m.evaluate(()=>scrollTo(0,0));await m.waitForTimeout(100);await m.screenshot({path:f('skaerm-'+w+'.png')});t(w+' px uden vandret rul',await m.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));let px=await m.evaluate(()=>[...paper.querySelectorAll('[data-l=bund] text')].find(e=>e.textContent.includes('OpenStreetMap')).getBoundingClientRect().height);t(w+' px: kildeangivelsen er læsbar',px>=8,px.toFixed(1)+' px høj');
if(w===375){let cd=await m.context().newCDPSession(m),r=await m.evaluate(()=>{let r=paper.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}),T=(type,pts)=>cd.send('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y],id)=>({x,y,id}))}),a=await S(m);
await T('touchStart',r&&[r]);for(let i=1;i<6;i++)await T('touchMove',[[r[0]+i*12,r[1]]]);await T('touchEnd',[]);await m.waitForTimeout(250);let c=await S(m);t('touch: træk panorerer',c.view.c+''!==a.view.c+''&&!c.m);
await T('touchStart',[[r[0]-30,r[1]],[r[0]+30,r[1]]]);for(let i=1;i<6;i++)await T('touchMove',[[r[0]-30-i*8,r[1]],[r[0]+30+i*8,r[1]]]);await T('touchEnd',[]);await m.waitForTimeout(250);let d=await S(m);t('touch: knib zoomer',d.view.u<c.view.u*.7&&!d.m,c.view.u+' -> '+d.view.u);
await m.touchscreen.tap(...r);await m.waitForTimeout(100);t('touch: tryk placerer markør',!!(await S(m)).m);
let mo=await ny({javaScriptEnabled:false,viewport:{width:375,height:812},isMobile:true},'file://'+f('side.html'));await mo.waitForTimeout(300);await mo.screenshot({path:f('mobil-embed.png')})}}
{let m=await ny({viewport:{width:1280,height:800}});await klar(m);let g=()=>m.evaluate(()=>{let r=paper.getBoundingClientRect(),k=document.querySelector('[data-gem=svg]').getBoundingClientRect();return[Math.max(0,Math.min(r.bottom,innerHeight)-Math.max(r.top,0))/r.height,k.top>0&&k.bottom<=innerHeight]});await m.focus('[data-s=kredit]');await m.evaluate(()=>document.querySelector('[data-s=kredit]').scrollIntoView({block:'center'}));await m.waitForTimeout(100);let a=await g();t('kortet er synligt, når de nederste felter udfyldes',a[0]>.6,Math.round(a[0]*100)+' %');await m.evaluate(()=>scrollTo(0,350));await m.waitForTimeout(100);t('gem-knapperne kan nås uden at rulle helt ned',(await g())[1])}
t('ingen netværkskald i app og eksport',net.length===0,net.length);t('ingen JavaScript-fejl',js.length===0,js.slice(0,3).join(' / '));
console.log('\n'+ok+' ok, '+fejl.length+' fejl'+(fejl.length?': '+fejl.join('; '):''));fs.writeFileSync(f('koder.json'),JSON.stringify(koder));await b.close();process.exit(fejl.length?1:0)})().catch(e=>{console.error(e);process.exit(2)});
