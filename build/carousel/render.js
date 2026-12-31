// node build/carousel/render.js DECK.json OUT_DIR NAME [slide numbers, e.g. 1,3]   -> NAME-01.jpg ... (1080x1350). Exit 1 if a check fails.
const fs=require('fs'),path=require('path');let pw;for(const m of['playwright','/opt/node-tools/node_modules/playwright','/opt/node22/lib/node_modules/playwright'])try{pw=pw||require(m)}catch(x){}
if(!pw){console.error('playwright not found: npm i -g playwright');process.exit(2)}
const K=__dirname,[,,df,out,name,only]=process.argv,D=JSON.parse(fs.readFileSync(df)),f=p=>fs.readFileSync(path.join(K,p));
const uri=p=>`data:image/${p.endsWith('png')?'png':'jpeg'};base64,${f('products/'+p).toString('base64')}`;
(async()=>{const br=await pw.chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await br.newPage({viewport:{width:1080,height:1350}});let bad=0;p.on('pageerror',e=>{bad=1;console.error('ERR',e.message)});
await p.setContent(`<!doctype html><style>${[900,700].map(w=>`@font-face{font-family:Mont;font-weight:${w};src:url(data:font/woff2;base64,${f(`../story/fonts/montserrat-latin-${w}-normal.woff2`).toString('base64')})}`).join('')}${f('style.css')}</style><body></body>`);
await p.addScriptTag({content:f('vendor/three.min.js').toString()});await p.addScriptTag({content:f('kit.js').toString()});
const need=new Set(D.slides.flatMap(s=>(s.props||[]).filter(o=>o.img).map(o=>o.img)));await p.evaluate(m=>start(m),Object.fromEntries([...need].map(k=>[k,uri(k)])));
fs.mkdirSync(out,{recursive:true});const n=D.slides.length,files=[];
for(let i=1;i<=n;i++){if(only&&!only.split(',').includes(String(i)))continue;const s=D.slides[i-1];if(s.pietro)s.pietroSrc=uri('pietro.png');const e=await p.evaluate(([s,i,n])=>slide(s,i,n),[s,i,n]);if(e.length){bad=1;console.error(`slide ${i}: ${e.join('; ')}`)}
 const fn=`${name}-${String(i).padStart(2,'0')}.jpg`;await p.screenshot({path:path.join(out,fn),type:'jpeg',quality:92});files.push(fn)}
await br.close();console.log(files.join(' '));process.exit(bad)})().catch(e=>{console.error(e.message);process.exit(1)});
