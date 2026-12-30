// node render.js TL.json EPISODE_DIR OUT_DIR all|cover|t1,t2,...   Draws the frames in headless Chromium, 4 pages at a time.
const fs=require('fs'),path=require('path');let pw;for(const m of['playwright','/opt/node-tools/node_modules/playwright','/opt/node22/lib/node_modules/playwright'])try{pw=pw||require(m)}catch(x){}
if(!pw){console.error('playwright not found: npm i -g playwright');process.exit(2)}
const K=__dirname,[,,tlf,ep,out,mode]=process.argv,tl=JSON.parse(fs.readFileSync(tlf)),b=w=>fs.readFileSync(`${K}/fonts/montserrat-latin-${w}-normal.woff2`).toString('base64');
const js=['kit.js','sets.js'].map(f=>fs.readFileSync(path.join(K,f),'utf8')).join('\n')+'\n'+fs.readFileSync(path.join(ep,'shots.js'),'utf8');
(async()=>{const br=await pw.chromium.launch();let bad=0;const mk=async()=>{const p=await br.newPage();p.on('pageerror',e=>{bad=1;console.error('ERR',e.message)});
await p.setContent(`<style>${[900,700].map(w=>`@font-face{font-family:Mont;font-weight:${w};src:url(data:font/woff2;base64,${b(w)})}`).join('')}</style><canvas id=k width=1080 height=1920></canvas>`);
await p.addScriptTag({content:js+';window.go=async j=>{await Promise.all(["900 20px Mont","700 20px Mont"].map(f=>document.fonts.load(f)));K0=document.getElementById("k");c=K0.getContext("2d",{willReadFrequently:true});init(j)};window.fr=t=>{if(t<0){c.setTransform(1,0,0,1,0,0);EP.cover()}else draw(t);return K0.toDataURL("image/jpeg",.95).slice(23)}'});await p.evaluate(j=>go(j),tl);return p};
const ts=mode=='all'?Array.from({length:Math.floor(tl.T*30)},(_,i)=>i/30):mode=='cover'?[-1]:mode.split(',').map(Number);fs.mkdirSync(out,{recursive:true});let i=0;
await Promise.all(Array.from({length:Math.min(4,ts.length)},async()=>{const p=await mk();while(i<ts.length){const k=i++;fs.writeFileSync(`${out}/${String(k).padStart(5,'0')}.jpg`,Buffer.from(await p.evaluate(t=>fr(t),ts[k]),'base64'))}}));await br.close();process.exit(bad)})().catch(e=>{console.error(e.message);process.exit(1)});
