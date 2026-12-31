// node build/promo/render.js THREE_DIR OUT_DIR [key ...]   Renders sponsored Stories (1080x1920 JPEG) from stories.json.
// THREE_DIR is the folder of `npm i three@0.170` (node_modules/three). Only needed when a Story is added or changed.
const fs=require('fs'),path=require('path');let pw;for(const m of['playwright','/opt/node22/lib/node_modules/playwright'])try{pw=pw||require(m)}catch(x){}
const D=__dirname,[,,three,out,...keys]=process.argv,S=JSON.parse(fs.readFileSync(`${D}/stories.json`));
const esc=s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;'),font=w=>`http://ibi.local/font/${w}`;
const html=s=>{const dark=s.ink!=='#ffffff';return `<!DOCTYPE html><meta charset=utf-8><script type=importmap>{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script><style>
${[700,900].map(w=>`@font-face{font-family:Mont;font-weight:${w};src:url(${font(w)})}`).join('')}
*{margin:0;box-sizing:border-box}body{width:1080px;height:1920px;overflow:hidden;font-family:Mont;color:${s.ink};text-align:center;background:radial-gradient(900px 800px at 50% 52%,#ffffff66,#fff0),linear-gradient(170deg,${s.bg[0]},${s.bg[1]})}
#gl{position:absolute;left:0;top:600px;width:1080px;height:860px}
.top{position:absolute;top:250px;left:70px;right:70px}.tag{display:inline-block;background:${dark?'#2a1238':'#fff'};color:${dark?'#fff':'#2a1238'};font-weight:700;font-size:34px;padding:14px 30px;border-radius:99px}
h1{font-weight:900;font-size:92px;line-height:1.04;letter-spacing:-2px;margin-top:30px;text-wrap:balance}h1 b{color:${dark?'#c4123a':'#ffe14d'};font-weight:900}
.bot{position:absolute;top:1398px;left:80px;right:80px}.sub{font-weight:700;font-size:38px;line-height:1.3;text-wrap:balance}
.cta{display:inline-block;margin-top:26px;background:#2a1238;color:#fff;font-weight:900;font-size:42px;padding:22px 46px;border-radius:99px;box-shadow:0 10px 0 #0003}
.at{margin-top:20px;font-weight:700;font-size:30px}</style>
<canvas id=gl></canvas><div class=top><span class=tag>${esc(s.tag)}</span><h1>${esc(s.title).replace(/\*(.+?)\*/g,'<b>$1</b>')}</h1></div>
<div class=bot><p class=sub>${esc(s.sub)}</p><div class=cta>${esc(s.cta)}</div><p class=at>@italianbeforeitaly</p></div><script type=module src=/scene.js></script>`};
(async()=>{const br=await pw.chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});fs.mkdirSync(out,{recursive:true});let bad=0;
const todo=keys.length?keys:Object.keys(S);
const one=async k=>{const s=S[k];if(!s)throw Error('unknown story '+k);const p=await br.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>{bad=1;console.error(k,e.message)});
await p.route('**/*',r=>{const u=new URL(r.request().url()).pathname;const f=u=='/'?null:u.startsWith('/font/')?`${D}/../story/fonts/montserrat-latin-${u.slice(6)}-normal.woff2`:u.startsWith('/three/')?path.join(three,u.slice(7)):u=='/scene.js'?`${D}/scene.js`:`${D}/art${u}`;
 return f?r.fulfill({path:f,headers:{'content-type':f.endsWith('.js')?'text/javascript':f.endsWith('.jpg')?'image/jpeg':'font/woff2'}}):r.fulfill({contentType:'text/html',body:html(s)})});
await p.goto('http://ibi.local/',{waitUntil:'load'});await p.evaluate(s=>stage(s,1080,860),s);
// text must stay clear of the 3D stage and inside the Story safe zone (250 px top, 250 px bottom)
const m=await p.evaluate(()=>({h:document.querySelector('.top').getBoundingClientRect().bottom,b:document.querySelector('.bot').getBoundingClientRect().bottom,w:document.documentElement.scrollWidth}));
if(m.h>665||m.b>1700||m.w>1080){bad=1;console.error('LAYOUT',k,JSON.stringify(m))}
await p.screenshot({path:`${out}/${k}.jpg`,type:'jpeg',quality:92});await p.close()};
for(let i=0;i<todo.length;i+=4)await Promise.all(todo.slice(i,i+4).map(one));await br.close();process.exit(bad)})().catch(e=>{console.error(e);process.exit(1)});
