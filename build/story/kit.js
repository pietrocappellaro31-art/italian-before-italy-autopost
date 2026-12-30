/* Italian Before Italy story kit: colorful cartoon stories told by the Fox (house standard, owner 30 Dec 2026).
   Guide: build/story/README.md. All coordinates are 1080x1920. e('n1') / z('n1') = start / end of a spoken line. */
const W=1080,H=1920,NV='#14234F',CR='#FFF6E3',RD='#F5473C',YE='#FFC933',TQ='#25B9C6',GR='#2DB673',PK='#FF8DB0',BL='#2F6BFF',OR='#FF8A2B',PU='#8A5BE8';
const cl=(v,a=0,b=1)=>Math.max(a,Math.min(b,v)),lerp=(a,b,k)=>a+(b-a)*k,seg=(t,a,b)=>cl((t-a)/(b-a));
const io=k=>k*k*(3-2*k),eo=k=>1-Math.pow(1-k,3),ei=k=>k*k*k;
const pop=(t,t0,d=.38)=>{const k=seg(t,t0,t0+d);if(k<=0)return 0;const c=1.9;return 1+(c+1)*Math.pow(k-1,3)+c*Math.pow(k-1,2)};
const rnd=i=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
let c;
function sh(fill,lw=6,st=NV){if(fill){c.fillStyle=fill;c.fill()}if(lw){c.lineWidth=lw;c.strokeStyle=st;c.lineJoin='round';c.lineCap='round';c.stroke()}}
function rr(x,y,w,h,r,fill,lw=6,st=NV){c.beginPath();c.roundRect(x,y,w,h,r);sh(fill,lw,st)}
function ci(x,y,r,fill,lw=6,st=NV){c.beginPath();c.arc(x,y,Math.max(0,r),0,7);sh(fill,lw,st)}
function el(x,y,a,b,fill,lw=6,st=NV,rot=0){c.beginPath();c.ellipse(x,y,Math.max(0,a),Math.max(0,b),rot,0,7);sh(fill,lw,st)}
function po(p,fill,lw=6,st=NV,close=true){c.beginPath();p.forEach((q,i)=>i?c.lineTo(q[0],q[1]):c.moveTo(q[0],q[1]));if(close)c.closePath();sh(fill,lw,st)}
function at(x,y,s,r,f){c.save();c.translate(x,y);c.rotate(r||0);if(Array.isArray(s))c.scale(s[0],s[1]);else c.scale(s,s);f();c.restore()}
function tx(s,x,y,size,col,o={}){c.font=`${o.w||800} ${size}px ${o.f||'Mont'}`;c.textAlign=o.a||'center';c.textBaseline='middle';if(o.st){c.lineWidth=o.lw||14;c.strokeStyle=o.st;c.lineJoin='round';c.strokeText(s,x,y)}c.fillStyle=col;c.fillText(s,x,y)}
function rays(x,y,R,n,rot,col){c.fillStyle=col;for(let i=0;i<n;i++){const a=rot+i*2*Math.PI/n,b=a+Math.PI/n;c.beginPath();c.moveTo(x,y);c.lineTo(x+R*Math.cos(a),y+R*Math.sin(a));c.lineTo(x+R*Math.cos(b),y+R*Math.sin(b));c.fill()}}
function grad(y0,y1,...cs){const g=c.createLinearGradient(0,y0,0,y1);cs.forEach((q,i)=>g.addColorStop(i/(cs.length-1),q));return g}
function shadow(x,y,a,b=18){c.fillStyle='rgba(20,35,79,.22)';c.beginPath();c.ellipse(x,y,a,b,0,0,7);c.fill()}
function timed(text,a,b){const ws=text.split(' ').map(s=>({s:s.replace(/\*/g,''),hl:s.includes('*')}));let tot=0;ws.forEach(w=>{w.k=tot;tot+=w.s.length+1.5+(/[.,?!]/.test(w.s)?3:0)});ws.forEach(w=>w.t=a+(b-a)*w.k/tot);return ws}
let TL,Ev,e,z,EP;const INK='#33103F',CRM='#FFF8E8',FX='#FF3A2B',YL='#FFD21F';
const mouth=(k,t)=>{const m=TL.mouth[k],i=(t-e(k))*30;if(i<0||i>=m.length)return 0;const a=Math.floor(i);return lerp(m[a],m[Math.min(a+1,m.length-1)],i-a)};
const T=(s,x,y,size,col,o={})=>tx(s,x,y,size,col,{f:'Mont',w:900,...o});
const wob=(t,k=1,p=0)=>Math.sin(t*k+p);
function glow(col,b){c.shadowColor=col;c.shadowBlur=b}function noglow(){c.shadowColor='transparent';c.shadowBlur=0}
function cam(x,y,s,f,r=0){c.save();c.translate(540,960);c.rotate(r);c.scale(s,s);c.translate(-x,-y);f();c.restore()}
function bg(...cs){c.fillStyle=grad(0,H,...cs);c.fillRect(-2500,-1500,7000,5000)}
function beam(x,y,ang,w,L,col){c.save();c.translate(x,y);c.rotate(ang);const g=c.createLinearGradient(0,0,0,L);g.addColorStop(0,col);g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.beginPath();c.moveTo(-w*.12,0);c.lineTo(w*.12,0);c.lineTo(w,L);c.lineTo(-w,L);c.fill();c.restore()}
function halo(x,y,r,col){const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,col);g.addColorStop(1,'rgba(255,255,255,0)');c.fillStyle=g;c.beginPath();c.arc(x,y,r,0,7);c.fill()}
function bokeh(t,n,col,sd=0){for(let i=0;i<n;i++){const x=rnd(i+sd)*1300-110+wob(t,.4,i)*20,y=(rnd(i*3+sd)*1900-t*30*(1+rnd(i))+3800)%1900,r=8+rnd(i*5+sd)*34;c.globalAlpha=.10+.16*rnd(i*7);ci(x,y,r,col,0)}c.globalAlpha=1}
function vig(col){const g=c.createRadialGradient(540,860,520,540,900,1250);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,col);c.fillStyle=g;c.fillRect(0,0,W,H)}
// figure: slim silhouette, one outline, light glow. feet at (x,y); about 700 tall
function fig(o){const{x,y,s=1,t=0,seed=0}=o,C=o.C||YL,K=o.K||'#FFEDB5',OL=o.ol||CRM,f=o.f||{};c.save();c.translate(x,y);c.scale(s*(o.flip?-1:1),s);if(o.rot)c.rotate(o.rot);
 if(!o.noshadow){c.fillStyle='rgba(51,16,63,.25)';c.beginPath();c.ellipse(0,6,105,16,0,0,7);c.fill()}
 const br=wob(t,3,seed)*4;c.translate(0,-(o.jump||0));
 const ik=(sx,sy,hx,hy,L,side)=>{const dx=hx-sx,dy=hy-sy,D=Math.min(Math.hypot(dx,dy),2*L-3),a=Math.atan2(dy,dx),q=Math.acos(D/(2*L)),p=[a+q,a-q].map(k=>[sx+L*Math.cos(k),sy+L*Math.sin(k)]);const el=(p[0][0]*side>p[1][0]*side)?p[0]:p[1];return[[sx,sy],el,[sx+D*Math.cos(a),sy+D*Math.sin(a)]]};
 const wk=o.walk;let legs;if(o.sit)legs=[[[-24,-300],[-70,-190],[-66,-20]],[[24,-300],[60,-190],[62,-20]]];else if(wk!==undefined)legs=[0,Math.PI].map((p,i)=>{const a=Math.sin(wk+p),b=Math.max(0,Math.cos(wk+p));return[[i?20:-20,-300],[a*62+12,-160-b*22],[a*92-b*14,-16-b*46]]});else legs=[[[-24,-300],[-30,-160],[-34,-18]],[[24,-300],[30,-160],[34,-18]]];
 const S=-520+br,L=o.lh||[-96,-300],R=o.rh||[96,-300],aL=ik(-54,S+16,L[0],L[1]+br*.5,122,o.eL||-1),aR=ik(54,S+16,R[0],R[1]+br*.5,122,o.eR||1);
 const line=(p,w,col)=>{c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.lineWidth=w;c.strokeStyle=col;c.lineJoin='round';c.lineCap='round';c.stroke()};
 const torso=()=>{c.beginPath();c.moveTo(-60,S);c.quadraticCurveTo(0,S-16,60,S);if(o.dress){c.quadraticCurveTo(50,-420,40,-390);c.lineTo(104,-212);c.quadraticCurveTo(0,-190,-104,-212);c.lineTo(-40,-390);c.quadraticCurveTo(-50,-420,-60,S)}else{c.lineTo(46,-292);c.quadraticCurveTo(0,-280,-46,-292)}c.closePath()};
 const HY=-628+br*1.2+(f.dy||0),LC=o.legc||C,shade=o.sh||'rgba(51,16,63,.16)';
 // fox tail
 if(o.fox){const w=wob(t,4.2)*18;const tail=()=>{c.beginPath();c.moveTo(20,-330);c.bezierCurveTo(150,-240,250+w,-300,236+w,-450);c.bezierCurveTo(232+w,-540,196+w,-585,176+w,-600);c.bezierCurveTo(176+w,-520,130+w*.5,-480,80,-440);c.bezierCurveTo(40,-410,10,-380,20,-330);c.closePath()};tail();glow(OL,26);sh(null,15,OL);noglow();tail();sh(C,0);c.save();tail();c.clip();c.beginPath();c.moveTo(120,-520);c.lineTo(168+w,-505);c.lineTo(196+w,-540);c.lineTo(222+w,-505);c.lineTo(290,-540);c.lineTo(290,-700);c.lineTo(120,-700);c.fillStyle=CRM;c.fill();c.restore()}
 // outline pass
 glow(OL,o.g===undefined?22:o.g);const OW=11;if(!o.nolegs)legs.forEach(l=>line(l,40+OW,OL));torso();sh(OL,OW,OL);if(!o.af){line(aL,34+OW,OL);line(aR,34+OW,OL)}headShape(o,HY,OW,OL,t,seed);noglow();
 // fill pass
 if(!o.nolegs)legs.forEach(l=>line(l,40,LC));
 const arms=()=>{for(const a of[aL,aR]){line(a,34,o.sl||C);if(o.K||!o.fox)line([[lerp(a[1][0],a[2][0],.45),lerp(a[1][1],a[2][1],.45)],a[2]],33,K);ci(a[2][0],a[2][1],19,o.fox?(o.glove||C):K,0)}};
 if(!o.af)arms();line([[0,S+10],[0,HY+40]],34,K);torso();sh(C,0);c.save();torso();c.clip();c.fillStyle=shade;c.fillRect(14,S-20,120,400);if(o.belly){el(0,-400,34,112,CRM,0)}if(o.apron){c.fillStyle=o.apron;c.fillRect(-44,-440,88,190)}if(o.stripe){c.strokeStyle=o.stripe;c.lineWidth=12;for(let q=S+20;q<-200;q+=32){c.beginPath();c.moveTo(-120,q);c.lineTo(120,q);c.stroke()}}c.restore();
 if(o.bow){po([[0,S+4],[-32,S-14],[-32,S+22]],o.bow,0);po([[0,S+4],[32,S-14],[32,S+22]],o.bow,0);ci(0,S+4,9,o.bow,0)}
 if(o.camera)at(0,-400+br,.72,0,()=>{line([[-40,-20],[-54,-160]],8,INK);line([[40,-20],[54,-160]],8,INK);rr(-58,-36,116,76,14,INK,6,CRM);ci(0,2,24,'#7FE9FF',6,CRM)});
 headFill(o,HY,K,C,f,t,seed);
 if(o.af){glow(OL,14);line(aL,34+OW,OL);line(aR,34+OW,OL);noglow();arms()}
 if(o.hold)o.hold(aL[2],aR[2]);c.restore()}
function hairPath(h,y){const p=new Path2D();const C=(x,yy,r)=>{p.moveTo(x+r,yy);p.arc(x,yy,r,0,7)};
 if(h=='afro')for(let i=0;i<12;i++){const a=Math.PI*(.93+i*.104);C(66*Math.cos(a),y-14+66*Math.sin(a),34)}
 if(h=='long'){p.moveTo(-70,y-6);p.bezierCurveTo(-76,y-88,76,y-88,70,y-6);p.lineTo(84,y+124);p.lineTo(-84,y+124);p.closePath()}
 if(h=='bun'){C(0,y-84,28);p.moveTo(-68,y+4);p.bezierCurveTo(-72,y-86,72,y-86,68,y+4);p.closePath()}
 if(h=='buns'){C(-46,y-66,28);C(46,y-66,28);p.moveTo(-68,y+4);p.bezierCurveTo(-72,y-86,72,y-86,68,y+4);p.closePath()}
 if(h=='spike'){[[-70,y-2],[-78,y-56],[-46,y-52],[-42,y-94],[-10,y-66],[8,y-104],[28,y-66],[56,y-88],[54,y-50],[80,y-48],[70,y-2]].forEach((q,i)=>i?p.lineTo(...q):p.moveTo(...q));p.closePath()}
 if(h=='short'){p.moveTo(-68,y+4);p.bezierCurveTo(-78,y-92,78,y-92,68,y+4);p.closePath()}
 if(h=='curl')[[-54,-40,28],[-26,-64,30],[8,-70,30],[40,-56,28],[60,-30,22]].forEach(q=>C(q[0],y+q[1],q[2]));return p}
function foxHead(y){const p=new Path2D();p.moveTo(-58,y-36);p.lineTo(-72,y-128);p.lineTo(-14,y-66);p.quadraticCurveTo(0,y-70,14,y-66);p.lineTo(72,y-128);p.lineTo(58,y-36);p.quadraticCurveTo(74,y-6,104,y+16);p.lineTo(76,y+22);p.lineTo(82,y+42);p.lineTo(48,y+40);p.quadraticCurveTo(24,y+66,0,y+76);p.quadraticCurveTo(-24,y+66,-48,y+40);p.lineTo(-82,y+42);p.lineTo(-76,y+22);p.lineTo(-104,y+16);p.quadraticCurveTo(-74,y-6,-58,y-36);p.closePath();return p}
function headShape(o,y,w,col){c.save();c.translate(0,y+60);c.rotate(o.tilt||0);c.translate(0,-y-60);c.lineWidth=w;c.strokeStyle=col;c.fillStyle=col;c.lineJoin='round';if(o.fox){const p=foxHead(y);c.stroke(p);c.fill(p)}else{ci(0,y,60,col,w,col);const p=hairPath(o.hair||'short',y);c.stroke(p);c.fill(p)}if(o.hat){el(0,y-36,104,20,col,w,col);rr(-54,y-104,108,70,34,col,w,col)}c.restore()}
function headFill(o,y,K,C,f,t,seed){c.save();c.translate(0,y+60);c.rotate(o.tilt||0);c.translate(0,-y-60);const lx=(f.lx||0)*12,ly=(f.ly||0)*7,D=INK;const HC=o.HC||INK;
 if(o.fox){const p=foxHead(y);c.fillStyle=C;c.fill(p);c.save();c.clip(p);c.fillStyle=CRM;c.beginPath();c.moveTo(-110,y+6);c.quadraticCurveTo(-52,y+2,-26,y+26);c.quadraticCurveTo(0,y+14,26,y+26);c.quadraticCurveTo(52,y+2,110,y+6);c.lineTo(110,y+90);c.lineTo(-110,y+90);c.fill();c.restore();for(const q of[-1,1])po([[q*58,y-104],[q*52,y-58],[q*28,y-74]],'#8E1230',0);
  for(const q of[-1,1]){const ex=q*30+lx*.7,ey=y-14+ly;if(f.happy){c.beginPath();c.arc(ex,ey+8,15,Math.PI*1.1,Math.PI*1.9);sh(null,8,CRM)}else if(f.wide){ci(ex,ey,21,'#fff',0);ci(ex+(f.lx||0)*6,ey+(f.ly||0)*6,7,D,0)}else{const sl=f.ang?1:.75;c.save();c.beginPath();c.moveTo(ex-q*20,ey+2);c.quadraticCurveTo(ex-q*2,ey-10*sl,ex+q*22,ey-15);c.quadraticCurveTo(ex+q*14,ey+17,ex-q*4,ey+13);c.quadraticCurveTo(ex-q*16,ey+11,ex-q*20,ey+2);c.fillStyle='#fff';c.fill();c.clip();ci(ex+(f.lx||0)*8,ey+1+(f.ly||0)*5,9.5,D,0);c.restore()}
   if(!f.happy){c.beginPath();const b=f.wide?-14:f.sad?6:0;c.moveTo(ex-q*20,ey-(f.sad?28:14)+(f.wide?-16:0));c.lineTo(ex+q*20,ey-(f.sad?18:30)+(f.wide?-6:0));sh(null,7,'#8E1230')}}
  el(lx,y+26+ly,13,9,D,0);const my=y+44+ly;if(f.open>.06){el(lx*.8,my+4,20,4+15*f.open,'#8E1230',0);if(f.open>.4)el(lx*.8,my+12*f.open+4,11,6,'#FF8E9B',0)}else{c.beginPath();if(f.m=='flat'){c.moveTo(lx-20,my);for(let i=1;i<6;i++)c.lineTo(lx-20+i*8,my+(i%2?-5:5))}else if(f.m=='sad')c.arc(lx,my+20,20,Math.PI+.5,-.5);else{c.moveTo(lx-24,my-2);c.quadraticCurveTo(lx+2,my+18,lx+34,my-12)}sh(null,7,D);if(f.m!='flat'&&f.m!='sad'){po([[lx+14,my+5],[lx+22,my+1],[lx+20,my+14]],'#fff',0)}}
  if(f.sweat)drops(t,y);if(o.halo){glow('#FFE14D',30);el(0,y-150+wob(t,3)*5,62,15,null,12,'#FFE14D');noglow()}c.restore();return}
 if(o.hair=='long'){c.fillStyle=HC;c.fill(hairPath('long',y))}
 ci(0,y,60,K,0);const h=o.hair||'short',hp=hairPath(h,y);
 c.save();if(h!='curl'&&h!='spike'){c.beginPath();c.rect(-130,y-150,260,150);c.ellipse(lx*.5,y+14,52,46,0,0,7);c.clip('evenodd');}
 c.fillStyle=HC;if(h=='curl')c.fill(hp);else if(h=='spike'){c.beginPath();c.rect(-120,y-140,240,112);c.clip();c.fill(hp)}else c.fill(hp);c.restore();
 for(const q of[-1,1]){const ex=q*23+lx,ey=y+4+ly;if(f.happy){c.beginPath();c.arc(ex,ey+7,12,Math.PI*1.1,Math.PI*1.9);sh(null,7,D)}else{const bl=((t+seed*1.7)%3.3)<.1?.12:1;el(ex,ey,f.wide?19:14,(f.wide?21:17)*bl,'#fff',f.wide?5:4,D);if(bl==1)ci(ex+(f.lx||0)*5,ey+(f.ly||0)*6,f.wide?6:8.5,D,0)}
  if(!f.nobrow){c.beginPath();const b=f.brow||0;c.moveTo(ex-q*13,ey-28-(f.wide?9:0)+b*7);c.lineTo(ex+q*13,ey-28-(f.wide?9:0)-b*5);sh(null,6.5,D)}}
 const my=y+34+ly;if(o.stache){c.beginPath();c.moveTo(lx,my-12);c.quadraticCurveTo(lx-34,my-18,lx-38,my+2);c.quadraticCurveTo(lx-14,my+4,lx,my-4);c.quadraticCurveTo(lx+14,my+4,lx+38,my+2);c.quadraticCurveTo(lx+34,my-18,lx,my-12);c.fillStyle=HC;c.fill()}
 const oy=o.stache?8:0;if(f.open>.06){el(lx,my+oy,15,3+13*f.open,'#8E1230',0)}else{c.beginPath();const m=f.m;if(m=='o')el(lx,my+oy,10,13,'#8E1230',0);else{if(m=='wob'){c.moveTo(lx-20,my);for(let i=1;i<6;i++)c.lineTo(lx-20+i*8,my+(i%2?-5:5))}else if(m=='sad')c.arc(lx,my+18,17,Math.PI+.5,-.5);else if(m=='smirk'){c.moveTo(lx-14,my+3);c.quadraticCurveTo(lx+8,my+9,lx+20,my-8)}else c.arc(lx,my-12+oy,17,.4,Math.PI-.4);sh(null,6.5,D)}}
 if(o.hat){el(0,y-36,104,18,CRM,0);rr(-54,y-104,108,70,34,CRM,0);c.fillStyle=FX;c.fillRect(-54,y-58,108,18)}
 if(o.shades)for(const q of[-1,1])rr(q*24+lx-22,y-12+ly,44,30,10,D,0);
 if(f.sweat)drops(t,y);c.restore()}
function drops(t,y){for(let i=0;i<3;i++){const k=(t*1.7+i*.33)%1;at([-80,82,-64][i]*(1+k*.25),y-50-20*k+k*k*60,1-k*.5,[-.5,.5,-.8][i],()=>{c.beginPath();c.moveTo(0,-15);c.quadraticCurveTo(13,5,0,10);c.quadraticCurveTo(-13,5,0,-15);sh('#8BEBFF',0)})}}
const fox=(t,o)=>fig({fox:true,C:FX,K:undefined,belly:true,legc:'#D9213A',t,glove:'#8E1230',...o});
const you=(t,o)=>fig({C:YL,K:'#FFD3A8',HC:'#8A4B14',hair:'curl',legc:'#0E9C94',camera:true,hat:true,t,seed:.5,...o});
const bar_=(t,o)=>fig({C:'#fff',K:'#FFE3CF',HC:INK,hair:'short',stache:true,apron:'#18C08F',bow:'#18C08F',legc:INK,t,seed:2,...o});
const HS=['afro','bun','long','spike','buns','short'];
const ext=(t,i,o,dk,lt)=>fig({C:dk,K:lt,HC:dk,sl:dk,ol:lt,g:6,hair:HS[i%6],dress:i%2==1,legc:dk,t,seed:i*1.3,f:{m:i%3?'smile':'o',happy:i%3==0,...o.f},...o});
function coin(x,y,r,t=0){at(x,y,[Math.abs(Math.cos(t))*.8+.2,1],0,()=>{glow('#FFE14D',16);ci(0,0,r,'#FFC400',5,CRM);noglow();T('€',0,3,r*1.25,'#A85B00')})}
function bigcup(w,t,col='#fff'){const h=w*.62;el(0,0,w*.78,w*.11,'rgba(51,16,63,.22)',0);el(0,-10,w*.76,w*.105,'#fff',7,CRM);el(0,-14,w*.6,w*.07,'#FFDCE4',0);c.beginPath();c.arc(w*.55,-h*.58,w*.17,0,7);sh(null,w*.075,'#fff');c.beginPath();c.moveTo(-w/2,-h);c.quadraticCurveTo(-w*.47,-12,-w*.2,-12);c.lineTo(w*.2,-12);c.quadraticCurveTo(w*.47,-12,w/2,-h);c.closePath();sh(col,0);c.save();c.clip();c.fillStyle='rgba(51,16,63,.10)';c.fillRect(w*.2,-h,w,h);c.fillStyle=FX;c.fillRect(-w,-h*.55,w*2,h*.12);c.restore()}
const cuptop=w=>{const h=w*.62;el(0,-h,w/2,w*.105,'#fff',0);el(0,-h+3,w*.44,w*.075,'#5A2410',0);el(-w*.05,-h+2,w*.3,w*.04,'#D08A45',0)};
function steam(t,x,y,s=1){c.lineCap='round';for(let i=0;i<3;i++){const k=(t*.55+i*.33)%1;c.beginPath();for(let j=0;j<=9;j++){const yy=y-k*70*s-j*10*s,xx=x+(i-1)*34*s+Math.sin(j*.75+t*4+i)*9*s;j?c.lineTo(xx,yy):c.moveTo(xx,yy)}c.lineWidth=10*s;c.strokeStyle=`rgba(255,255,255,${.8*Math.sin(k*Math.PI)})`;c.stroke()}}
function roofs(t,y,dk,md,win,px=0){for(let L=0;L<2;L++){c.save();c.translate(px*(L?1:.5),0);const col=L?dk:md;let x=-700;for(let i=0;x<2600;i++){const w=110+rnd(i*2+L*9)*120,h=(L?150:300)+rnd(i*5+L*3)*(L?170:230);c.fillStyle=col;c.fillRect(x,y-h,w+2,h+700);c.beginPath();c.moveTo(x-10,y-h);c.lineTo(x+w/2,y-h-38);c.lineTo(x+w+12,y-h);c.fill();if(i%5==2){c.fillRect(x+w*.3,y-h-190,44,200);c.beginPath();c.moveTo(x+w*.3-8,y-h-186);c.lineTo(x+w*.3+22,y-h-250);c.lineTo(x+w*.3+52,y-h-186);c.fill()}if(i%7==4){c.beginPath();c.arc(x+w/2,y-h-10,w*.45,Math.PI,0);c.fill();c.fillRect(x+w/2-5,y-h-w*.45-40,10,40)}c.fillStyle=win;for(let r=0;r<Math.floor(h/62);r++)for(let k=0;k<2;k++)if(rnd(i*31+r*7+k+L)>.45){c.globalAlpha=.75;c.beginPath();c.roundRect(x+w*(.22+.36*k),y-h+26+r*62,22,32,[11,11,2,2]);c.fill();c.globalAlpha=1}x+=w}c.restore()}}
function bulbs(t,y0,dip,x0=-100,x1=1180){c.beginPath();c.moveTo(x0,y0);c.quadraticCurveTo((x0+x1)/2,y0+dip*2,x1,y0);sh(null,4,'rgba(255,255,255,.6)');for(let i=1;i<14;i++){const k=i/14,x=lerp(x0,x1,k),y=y0+dip*4*k*(1-k)*1;glow('#FFE98A',22);ci(x,y+12,10,wob(t,5,i*2)>-.7?'#FFF3B0':'#FFC94D',0);noglow()}}
function floor(y,a,b){c.fillStyle=grad(y,H,a,b);c.fillRect(-1500,y,5000,1500)}
function bubble(t,o){const p=pop(t,o.a-.1,.28);if(p<=0||t>o.out)return;const q=1-ei(seg(t,o.out-.12,o.out)),size=o.size||64;c.font=`900 ${size}px Mont`;const ws=timed(o.it,o.a,o.b);const L=[];{let cur=[],w=0;const sp=size*.28;for(const g of ws){const ww=c.measureText(g.s).width;if(cur.length&&w+ww>(o.maxw||760)){L.push({l:cur,w:w-sp});cur=[];w=0}cur.push({...g,x:w});w+=ww+sp}L.push({l:cur,w:w-sp})}
 c.font=`700 ${o.es||40}px Mont`;const ew=o.en?c.measureText(o.en).width:0,w=Math.max(ew,...L.map(l=>l.w))+80,h=L.length*size*1.12+(o.en?64:4)+46,col=o.bg||'#fff',tc=o.tc||INK;
 at(o.x,o.y,p*q,(o.r||0)+wob(t,2)*.006,()=>{const X=o.tx-o.x,Y=o.ty-o.y,bx=cl(X*.8,-w/2+70,w/2-70);const path=()=>{c.beginPath();c.roundRect(-w/2,-h/2,w,h,34);c.moveTo(bx-28,h/2-4);c.lineTo(X,Y);c.lineTo(bx+28,h/2-4);c.closePath()};glow(o.gl||'#fff',26);path();sh(col,0);noglow();path();sh(col,7,o.ol||INK);c.beginPath();c.roundRect(-w/2+3,-h/2+3,w-6,h-6,30);c.fillStyle=col;c.fill();
 L.forEach((l,i)=>l.l.forEach(g=>{c.globalAlpha=.14+.86*seg(t,g.t-.04,g.t+.08);T(g.s,-l.w/2+g.x,-h/2+26+size*.56+i*size*1.12,size,g.hl?(o.col||FX):tc,{a:'left'});c.globalAlpha=1}));
 if(o.en){const a=o.ea||lerp(o.a,o.b,.4);c.globalAlpha=seg(t,a,a+.15);T(o.en,0,h/2-46,o.es||40,o.ec||'#7A5C8C',{w:700});c.globalAlpha=1}})}
function tag(s,x,y,t,t0,o={}){const p=pop(t,t0,.26);if(p<=0)return;at(x,y,p,o.r||0,()=>{const z0=o.size||44;c.font=`900 ${z0}px Mont`;const w=c.measureText(s).width+z0*1.1,h=z0*1.65;glow(o.gl||o.bg||'#fff',24);rr(-w/2,-h/2,w,h,16,o.bg||'#fff',0);noglow();rr(-w/2,-h/2,w,h,16,o.bg||'#fff',6,o.ol||'#fff');T(s,0,2,z0,o.col||INK)})}
function stat(a,b,x,y,t,t0,o={}){const k=seg(t,t0,t0+.2);if(k<=0)return;c.globalAlpha=k;T(a,x,y,34,'#fff',{w:700,st:o.st||INK,lw:9});const q=o.bump?1+.35*(1-seg(t,o.bump,o.bump+.2))*(t>=o.bump?1:0):1;at(x,y+88,q,0,()=>T(b,0,0,130,o.col||YL,{st:o.st||INK,lw:20}));c.globalAlpha=1}
function cross(x,y,r,t,t0){const k=seg(t,t0,t0+.08),q=seg(t,t0+.08,t0+.16);if(k<=0)return;const l=(a,b,c1,d,kk,w,col)=>{if(kk<=0)return;c.beginPath();c.moveTo(a,b);c.lineTo(lerp(a,c1,kk),lerp(b,d,kk));c.lineCap='round';sh(null,w,col)};for(const[w,col]of[[r*.42,'#fff'],[r*.28,FX]]){l(x-r,y-r*.8,x+r,y+r*.8,k,w,col);l(x+r,y-r*.8,x-r,y+r*.8,q,w,col)}}
function caption(t,text,a,b,out,o={}){if(t<a-.1||t>out)return;const ws=timed(text,a,b),ch=[];let se=[];const n0=o.n||3,fl=()=>{const n=Math.ceil(se.length/n0);let q=0;for(let u=0;u<n;u++){const m=Math.ceil((se.length-q)/(n-u));ch.push(se.slice(q,q+m));q+=m}se=[]};ws.forEach(w=>{se.push(w);if(/[.?!,]$/.test(w.s))fl()});if(se.length)fl();let i=0;ch.forEach((g,k)=>{if(t>=g[0].t-.04)i=k});const g=ch[i],S=o.size||70;c.font=`900 ${S}px Mont`;const sp=S*.28;let w=-sp;g.forEach(q=>{q.w=c.measureText(q.s).width;q.x=w+sp;w+=q.w+sp});const s=Math.min(1,820/w);at(520,o.y||1345,s*(.94+.06*seg(t,g[0].t-.04,g[0].t+.08)),0,()=>g.forEach(q=>{const k=seg(t,q.t-.04,q.t+.07);c.globalAlpha=.45+.55*k;T(q.s,-w/2+q.x,0,S,q.hl?YL:'#fff',{a:'left',st:INK,lw:18});c.globalAlpha=1}))}
function world(t){let i=0;EP.shots.forEach((b,k)=>{if(t>=b[0])i=k});const ty=EP.shots[i][2],D={tail:.42,l:.24,u:.26,zoom:.2,iris:.34,cut:0}[ty]||0,u=D?(t-EP.shots[i][0])/D:1;const run=(k,f)=>{c.save();c.beginPath();c.rect(0,0,W,H);c.clip();if(f)f();EP.shots[k][1](t);c.restore()};
 if(!i||u>=1){run(i);return}const k=io(u);
 if(ty=='l'||ty=='u'){const d=ty=='l'?[W,0]:[0,H];run(i-1,()=>c.translate(-d[0]*k,-d[1]*k));c.save();c.translate(d[0]*(1-k),d[1]*(1-k));run(i);c.restore()}
 else if(ty=='zoom'){run(i,()=>{c.translate(540,900);const s=1.5-.5*eo(u);c.scale(s,s);c.translate(-540,-900)});c.globalAlpha=1-u;c.fillStyle='#fff';c.fillRect(0,0,W,H);c.globalAlpha=1}
 else if(ty=='iris'){run(i-1);c.save();c.beginPath();c.arc(540,960,1150*k,0,7);c.clip();run(i);c.restore();c.beginPath();c.arc(540,960,1150*k,0,7);sh(null,26,'#fff')}
 else if(ty=='tail'){const X=lerp(-900,W+900,u);run(i-1);c.save();c.beginPath();c.rect(0,0,Math.max(0,X),H);c.clip();run(i);c.restore();/* the fox's tail sweeps the scene away */at(X,960,1,-.12,()=>{const p=()=>{c.beginPath();c.moveTo(-900,-300);c.bezierCurveTo(-500,-1350,350,-1300,620,-700);c.quadraticCurveTo(760,-300,980,0);c.quadraticCurveTo(700,350,560,760);c.bezierCurveTo(300,1300,-500,1350,-900,300);c.closePath()};p();sh(FX,30,CRM);c.save();p();c.clip();c.beginPath();c.moveTo(300,-1400);for(let i=0;i<=8;i++)c.lineTo(i%2?470:330,-1200+i*300);c.lineTo(1200,1400);c.lineTo(1200,-1400);c.fillStyle=CRM;c.fill();c.strokeStyle='#D9213A';c.lineWidth=22;for(let i=0;i<6;i++){c.beginPath();c.moveTo(-800,-700+i*280);c.quadraticCurveTo(-300,-760+i*290,100,-680+i*270);c.stroke()}c.restore()})}}
function moving(t){return EP.shots.some(b=>{const D={tail:.42,l:.24,u:.26,zoom:.2}[b[2]]||0;return D&&t>=b[0]-.01&&t<b[0]+D})||(EP.blur||[]).some(q=>t>q[0]&&t<q[1])}
/* running meter under the header: {label, from, to, v0, steps:[[time,value,seconds]], read:v=>text} */
function meter(t){const m=EP.meter;if(!m||t<m.from||t>m.to)return;let v=m.v0;for(const[q,b,d]of m.steps)v=lerp(v,b,io(seg(t,q,q+d)));c.globalAlpha=seg(t,m.from,m.from+.2);T(m.label,160,262,32,'#fff',{a:'left',st:INK,lw:9});T(m.read(v),850,262,38,v>.4?YL:'#fff',{a:'right',st:INK,lw:10});rr(160,288,690,24,12,INK,5,'#fff');rr(163,291,684*v,18,9,v>.4?FX:'#2FE0A0',0);c.globalAlpha=1}
let A,K0;function draw(t){c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;if(moving(t)){const N=10;A=A||new OffscreenCanvas(W,H);const g=A.getContext('2d');for(let i=0;i<N;i++){world(t+(i/N)*.027);g.globalAlpha=1/(i+1);g.drawImage(K0,0,0)}c.drawImage(A,0,0)}else world(t);
 meter(t);const ks=Object.keys(Ev);for(const k in EP.caps){const j=ks.indexOf(k),out=Math.min(z(k)+.35,j+1<ks.length?e(ks[j+1])-.02:z(k)+.9);caption(t,EP.caps[k],e(k),z(k)-.12,out,(EP.capOpt||{})[k]||{})}
 if(t<EP.handleUntil)T('@italianbeforeitaly',520,1436,28,'#fff',{w:700,st:INK,lw:8})}
function init(j){TL=j;Ev=j.E;e=k=>Ev[k][0];z=k=>Ev[k][1];EP=episode()}
