/* 1 Jan 2027, 12:35: the Fox steals your hotel breakfast because you were too shy to say "Non ho capito". Real 3D (kit3d.js). */
const plate3=(p,n=1)=>{put('plate',()=>grp(mesh(G.turn([[0,0],[.75,0],[.9,.12],[.86,.14],[.7,.05],[0,.05]]),china('#fff'))),p.x,p.y-10,{z:p.z+22,s:1.2*p.s});if(n)croissant3(p.x,p.y-24*p.s,.55*p.s,{z:p.z+30})};
const speed=(t,x,y,n=7)=>{c.strokeStyle='rgba(255,255,255,.85)';c.lineCap='round';for(let i=0;i<n;i++){const k=(t*3+i/n)%1,yy=y-120+i*40;c.lineWidth=8-i%3*2;c.beginPath();c.moveTo(x-420+k*60,yy);c.lineTo(x-420+k*60+120+rnd(i)*120,yy);c.stroke();c.beginPath();c.moveTo(x+300+k*60,yy+20);c.lineTo(x+300+k*60+110,yy+20);c.stroke()}};
const minis=(t,x,y,n)=>{for(let i=0;i<5;i++){const u=t-(e('n1')+.4+(4-i)*.35),X=x-136+i*68;ci(X,y,24,'rgba(51,16,63,.12)',0);const d=(q)=>{c.save();c.translate(q[0],q[1]);c.rotate(q[2]||0);c.beginPath();c.arc(0,8,22,PI*1.05,PI*1.95);c.lineWidth=16;c.strokeStyle='#E8962E';c.lineCap='round';c.stroke();c.lineWidth=3;c.strokeStyle=INK;c.stroke();c.restore()};if(u<0)d([X,y]);else if(u<.7)d([X+u*140,y+u*u*900-u*240,u*8])}};
function s1(t){const L=z('n1'),q=eo(seg(t,L-.35,L+.1)),h=t>L-.4;cam(lerp(540,560,seg(t,0,L)),lerp(960,945,seg(t,0,L)),1+.06*seg(t,0,L)+q*.1,()=>{bg('#ff5a00','#ff8a1f','#ffc24e','#ffe48a');for(let i=0;i<6;i++)beam(760,880,PI+(-1.2+i*.48)+wob(t,.6,i)*.08,170,1300,'rgba(255,250,200,.3)');halo(760,930,520,'rgba(255,255,255,.7)');
  floor3('#19c2b4',{tile:'#12a89c',size:3.4,r:.35});stage3(760,'#ffd23d',3.2,{z:-80});
  const r=18*Math.abs(wob(t,5));fox(t,{x:770,y:1545-r,s:1.02,z:-60,nolegs:true,lh:[-200,-560],rh:[190,-600],f:{open:h?.8:0,ang:true,lx:-.7,ly:.3,happy:h}});
  const n=5-[.4,.75,1.1,1.45,1.8].filter(k=>t>e('n1')+k).length;tray3(770,1390,5-n,1.25,{z:60,turn:.15});
  you(t,{x:230,y:1400,s:.94,z:30,hat:false,camera:false,tilt:wob(t,18)*.03,lh:[-120,-590],rh:[150,-420,80],f:{wide:true,lx:.8,ly:-.3,m:'o',sweat:true},hold:(a,b)=>plate3(b,0)});
  for(let i=0;i<5;i++){const u=t-(e('n1')+.4+(4-i)*.35);if(u>0&&u<.6){const k=u/.6;croissant3(lerp(310,760,k),lerp(1010,1330,k)-260*4*k*(1-k),.6,{z:lerp(140,60,k),r:k*6})}}},{pitch:.17});
 at(262,700,1,-.04,()=>{glow('#000',24);rr(-190,-66,380,132,30,'#fffaf0',0);noglow();T('BREAKFAST',0,-32,34,INK);minis(t,0,24)});
 cam(540,960,1,()=>{const w=timed('If I wanted to *steal your *breakfast in *Italy,',e('n1'),L-.25),on=k=>seg(t,w[k].t-.05,w[k].t+.08),S=(txt,x,y,s,k,col)=>text3(txt,x,y-8*Math.sin(on(k)*PI),s,on(k)>.5&&col?col:'#ffffff',{z:250,each:()=>({s:1+.1*Math.sin(on(k)*PI)})});
  S('If I wanted to',540,300,76,0);S('steal your',540,398,96,4,YL);S('breakfast',540,512,128,6,YL);S('in Italy,',540,622,84,8)},{still:true,pitch:-.05,floor:false,dof:0})}
function s2(t){const a=e('n2'),X=z('n2')-.12,hit=t>X,k=io(seg(t,a,a+.7));cam(lerp(600,560,seg(t,a-.2,X)),900,1.05+.08*eo(seg(t,X,X+.12)),()=>{bg('#1a86ff','#5cc8ff','#c8f4ff');halo(300,700,520,'rgba(255,255,255,.6)');floor3('#fff3c4',{tile:'#ffe08a',size:3.2,r:.4});
  set3('bfwin',()=>{const q=grp();for(const x of[-6,0,6]){const w=grp(mesh(new THREE.ShapeGeometry(archS(1.9,4)),new THREE.MeshBasicMaterial({map:winTex(),toneMapped:false}),{p:[0,0,.06],noshadow:true}),mesh(G.box(4.3,.3,.7,.08),mat('#fff8ea',{r:.4}),{p:[0,-.1,.3]}));w.position.set(x,3,0);q.add(w)}q.add(mesh(new THREE.PlaneGeometry(80,40),mat('#3d9cff',{r:.85}),{p:[0,18,-.05]}));q.position.z=-7;return q},true);
  chair(340,1400,-40);you(t,{x:340,y:1400,z:-40,s:1.02,sit:true,hat:false,camera:false,lh:[-96,-330],rh:[96,-330],f:hit?{wide:true,lx:1,m:'o'}:{lx:.6,ly:.4,m:'smile',happy:true}});
  put('bftable',()=>grp(mesh(G.cyl(),mat('#fff',{r:.3}),{p:[0,1.25,0],s:[.12,2.5,.12]}),mesh(G.cyl(),china('#fff'),{p:[0,2.55,0],s:[1.9,.12,1.9]}),mesh(G.torus(1.9,.05),mat('#ff5a2b'),{p:[0,2.6,0],r:[PI/2,0,0]})),560,1400,{z:60});plate3({x:520,y:1150,z:60,s:1.15},1);
  fox(t,{x:lerp(900,830,k),y:1400,s:1.06,z:20,eL:1,lh:[lerp(-100,-250,k),lerp(-300,-300,k),60],rh:[120,-470],f:hit?{lx:.6,m:'smile',wide:true}:{lx:-.9,ang:true}})});
 cross(600,1110,120,t,X);tag('TOO OBVIOUS',540,430,t,X+.06,{bg:'#ff3a2b',col:'#fff',size:84,r:-.05})}
function s3(t){const a=e('n3'),L=z('n3'),lk=L-.2,p=eo(seg(t,lk-.25,lk));cam(560,900,1.03+.06*seg(t,a,L),()=>{bg('#4b12d6','#8a3bff','#c58bff');for(let i=0;i<5;i++)beam(540,200,-.6+i*.3,150,1500,'rgba(255,240,180,.16)');halo(560,980,600,'rgba(255,220,120,.45)');floor3('#7a2ff0',{tile:'#6a22e0',size:3.4,r:.3});stage3(560,'#ffd23d',4.2);
  you(t,{x:330,y:1400,s:1.05,hat:false,camera:false,lh:[-96,-330],rh:[96,-330],f:t>lk?{wide:true,m:'flat',sweat:true,lx:.6}:{lx:.6,m:'smile'}});
  fox(t,{x:800,y:1400,s:1.06,flip:true,tilt:.08,lh:[-120,-330],rh:[150,-560,60],f:{ang:true,lx:-.8,m:'smile',open:.2+.25*wob(t,14)}});
  for(let i=0;i<3;i++){const q=pop(t,a+.35+i*.2);if(q>0)tile3(lerp(330+(i-1)*120,330+(i-1)*70,p),lerp(880,980,p)+wob(t,3,i)*8,.9*q*(1-.3*p),['?','?','?'][i],{col:['#ffd21f','#7fe0ff','#ff8fb8'][i],z:160,r:wob(t,2,i)*.15})}
  if(t>lk-.25)padlock3(330,lerp(760,1030,p),1.3*pop(t,lk-.25),{z:230,r:wob(t,6)*.06*(1-seg(t,lk,lk+.5))})});
 tag('3 WORDS',330,430,t,a+.9,{bg:YL,size:72,r:.04})}
function lobby(t,o={}){hotel3(t);desk3(t,o.dx||640,o.dw||900);bell3(o.bx||820,1086,o.bs||1.5,{z:70})}
function s4(t){const a=e('n4'),L=z('n4'),fast=t>a+.45,k=seg(t,a-.1,L);cam(lerp(700,760,k),880,1.02+.05*k,()=>{lobby(t);suitcase3(150,140,.9,'#ff3a2b');
  clerk3(t,{x:1050,z:-230,lh:[-130,fast?-620+wob(t,14)*60:-440],rh:[120,fast?-600-wob(t,13)*60:-430],f:{open:fast&&t<L?.45+.45*Math.abs(Math.sin(t*26)):0,lx:-.8,m:'smile'}});
  you(t,{x:430,y:1400,s:1.05,z:110,hat:true,camera:true,rh:[110,-300],lh:[-96,-300],f:fast?{wide:true,lx:.9,m:'wob',sweat:t>a+1.2}:{lx:.9,m:'smile'}})},{yaw:-.08});
 if(fast&&t<L)speed(t,600,470);
 bubble(t,{it:'La colazione è dalle sette alle dieci!',en:'(very, very fast)',a:a+.45,b:a+1.25,out:L+.05,x:600,y:478,tx:980,ty:700,size:68,es:40,maxw:820})}
function s5(t){const a=e('n5'),ct=a+.95,got=t>ct,Wd=['LA','COLAZIONE','DALLE','SETTE','ALLE','DIECI','???'];cam(540,960,1+.1*seg(t,a,z('n5')),()=>{bg('#ff1f5a','#ff5a7a','#ffb3c1');rays(540,1060,1700,18,t*.35,'rgba(255,255,255,.13)');halo(540,1000,620,'rgba(255,240,200,.5)');
  for(let i=0;i<7;i++){if(i==1&&got)continue;const k=((t-a)*.9+i*.19)%1.4-.2;text3(Wd[i],lerp(-200,1300,k),[470,560,660,760,520,700,610][i],i==1?86:74,i%2?'#ffd21f':'#ffffff',{z:[-200,80,-100,20,-260,-40,-150][i],turn:-.4,r:wob(t,3,i)*.1})}
  you(t,{x:440,y:2120,s:1.7,hat:true,camera:false,lh:[-150,-520],rh:[150,-640,80],f:{wide:!got,happy:got,m:got?'smile':'o',lx:got?-.2:.9,ly:-.3},hold:(l,r)=>{net3(r,-.3+.5*io(seg(t,ct-.35,ct)));if(got)text3('COLAZIONE',r.x-120,r.y-300*r.s,60,'#ffd21f',{z:r.z+40,r:.15})}})},{floor:false,pitch:.05});
 if(got)tag('1 WORD',300,1180,t,ct+.05,{bg:'#fff',col:'#E8186A',size:70,r:-.05})}
function s6(t){const a=e('n6'),L=z('n6'),pf=L-.9,k=seg(t,a,L);cam(lerp(560,600,k),900,1.06+.04*k,()=>{lobby(t,{dx:700,bx:880});
  clerk3(t,{x:1130,lh:[-96,-330],rh:[96,-330],f:{lx:-.8,m:'smile',happy:t>pf}});
  you(t,{x:560,y:1400,s:1.06,z:110,hat:true,camera:true,rh:t>pf?[150,-640,60]:[110,-300],lh:[-96,-300],f:t>pf?{happy:true,m:'smile',lx:.5}:{lx:.8,m:'wob',sweat:true}});
  const pk=eo(seg(t,a+.3,a+.8));fox(t,{x:lerp(-120,120,pk),y:1400,s:.98,z:-40,tilt:-.12,rh:[150,-520],lh:[-96,-330],f:{ang:true,lx:.9,m:'smile',happy:t>pf+.2}})},{yaw:.06});
 stat('TIMES YOU ASKED','0',800,385,t,a+.4,{bump:pf});
 bubble(t,{it:'Perfect!',a:pf,b:pf+.4,out:e('n7')-.12,x:400,y:500,tx:540,ty:650,size:96})}
function s7(t){const a=e('n7'),L=z('n7'),m=lerp(540,630,eo(seg(t,a+.2,a+.95)));cam(560,900,1.02,()=>{bg('#ffb800','#ffd84a','#fff1a8');for(let i=0;i<6;i++)beam(540,300,-.75+i*.3,130,1500,'rgba(255,255,255,.2)');floor3('#ff8fb8',{tile:'#ff77a8',size:3.2,r:.35});wall3('#ffcf3a',-700);
  clock3(540,560,165,m,{z:-300});
  you(t,{x:lerp(150,700,seg(t,a,L+.2)),y:1400,s:1.02,z:60,hat:false,camera:false,walk:t*7,lh:[-140,-620],rh:[140,-640],f:{happy:true,m:'o',ly:-.5}});zzz3(t,lerp(200,750,seg(t,a,L+.2)),760,120)},{pitch:.08});
 tag('10:30',820,930,t,a+1.0,{bg:'#fff',col:'#E8186A',size:84,r:.06})}
function s8(t){const a=e('n8'),L=z('n8'),bite=t>L-.55,k=eo(seg(t,a-.1,a+.5));cam(560,900,1.03+.06*seg(t,a,L),()=>{bg('#09a86e','#2fd68f','#b8f7c8');halo(700,820,560,'rgba(255,255,255,.5)');floor3('#ffd24d',{tile:'#ffc22a',size:3.4,r:.35});
  set3('buffet',()=>{const q=grp(mesh(G.box(8.6,2.6,2.2,.08),mat('#ffffff',{r:.6}),{p:[0,1.3,0]}),mesh(G.box(8.7,.2,2.3,.08),mat('#ff6fa8',{r:.4}),{p:[0,2.62,0]}));for(const x of[-2.8,0,2.8])q.add(mesh(G.cyl(),chrome(),{p:[x,2.78,0],s:[1.1,.06,.7]}));q.add(mesh(G.box(1.3,.9,.08,.03),mat('#fffaf0'),{p:[-2.8,3.3,.6],r:[-.3,0,0]}));q.position.set(X3(560),0,-2.5);return q});
  card3('chiuso',370,1060,120,60,(w,h)=>{c.fillStyle='#fffaf0';c.fillRect(0,0,w,h);T('CHIUSO',w/2,h/2+2,26,'#E8186A')},{z:-160,d:3,r:-.02});
  you(t,{x:230,y:1400,s:.98,z:140,hat:false,camera:false,lh:[-96,-300],rh:[150,-420,80],f:{m:'sad',sad:true,lx:.8,sweat:true},hold:(l,r)=>plate3(r,0)});
  fox(t,{x:740,y:lerp(1500,1400,k),s:1.04,z:20,lh:[-96,-330],rh:[120,-600,80],f:{happy:!bite,ang:bite,open:bite?.6:0,lx:-.6,m:'smile'},hold:(l,r)=>croissant3(r.x,r.y-10,1.25*r.s,{z:r.z+40,bite:bite,r:.3})})},{pitch:.1});
 stat('CROISSANTS LEFT',bite?'0':'1',800,385,t,a+.6,{bump:L-.55})}
function s9(t){const a=e('n9'),k=io(seg(t,a+.7,a+1.1));cam(lerp(560,500,k),lerp(910,870,k),1.02+.1*k,()=>{bg('#0a3cff','#2f7bff','#9ad0ff');for(let i=0;i<7;i++)beam(730,460,-1.3+i*.43+wob(t,.7,i)*.05,160,1300,'rgba(255,255,200,.28)');floor3('#2f6bff',{tile:'#2a5ee8',size:3.4,r:.35});
  stage3(745,'#ffd23d',2.0);board3('orari',275,960,300,390,(w,h)=>{c.fillStyle=CRM;c.fillRect(0,0,w,h);T('COLAZIONE',w/2,54,44,INK);T('breakfast',w/2,98,30,'#7A5C8C',{w:700});c.fillStyle=INK;c.fillRect(24,122,w-48,5);T('7:00',w/2,190,70,'#0A8A62');T('10:00',w/2,300,70,FX)},{z:60,turn:.18});box3(275,1275,30,260,30,'#ff9d1f',{z:30});
  fox(t,{x:745,y:1400,s:1.1,halo:true,lh:[lerp(-60,-215,k),lerp(-400,-520,k)],rh:[lerp(60,150,k),-400],eR:1,f:{happy:t<a+.8,lx:-.8,m:'smile'},tilt:-.05})});
 tag('ASKING AGAIN = POLITE',540,420,t,a+.9,{bg:'#fff',col:'#0A5CE8',size:60,r:-.03})}
function s10(t){const a=e('n10')-.35,r=t<a+.72;if(r){const u=seg(t,a,a+.72);u<.5?s8(lerp(z('n8'),e('n8')-.05,u*2)):s6(lerp(z('n6'),e('n6'),(u-.5)*2));c.fillStyle='rgba(51,16,63,.25)';c.fillRect(0,0,W,H);for(let i=0;i<9;i++){const y=(rnd(i+Math.floor(t*30))*H);c.fillStyle='rgba(255,255,255,.35)';c.fillRect(0,y,W,5+rnd(i)*16)}at(540,900,1+wob(t,20)*.03,0,()=>{for(const q of[-90,50])po([[q+70,-80],[q+70,80],[q-50,0]],'#fff',0)});return}
 cam(600,900,1.05+.08*seg(t,a+.7,z('n10')),()=>{lobby(t,{dx:560,bx:760});fox(t,{x:870,y:1400,s:1.08,z:60,af:true,lh:[70,-430,95],rh:[-70,-400,105],f:{wide:true,lx:-.6,m:'wob',sweat:true},tilt:.05});you(t,{x:360,y:1400,s:1.04,z:110,hat:true,camera:true,lh:[-96,-300],rh:[96,-300],f:{brow:1,lx:.8,m:'smirk'}})});tag('HOW TO BEAT ME',540,420,t,a+.8,{bg:YL,size:80,r:-.03})}
function s11(t){const a=e('c1'),L=z('c1'),d=t>L-.3;cam(700,880,1.04+.05*seg(t,a,L+.3),()=>{lobby(t);
  clerk3(t,{x:1050,lh:[-96,-330],rh:d?[130,-560]:[96,-330],f:{lx:-.8,m:'smile',happy:d}});
  you(t,{x:520,y:1400,s:1.08,z:110,hat:true,camera:false,rh:[180,-460,60],lh:[-104,-400],f:{open:mouth('c1',t),m:'smile',lx:.8,brow:.5}});
  const fall=seg(t,L-.35,L+.5);fox(t,{x:180,y:1400,s:.96,z:-140,rot:d?wob(t,40)*.015:0,lh:d?[-90,-660]:[-140,-520,60],rh:d?[90,-660]:[140,-520,60],f:d?{wide:true,open:.9,lx:.5,sweat:true}:{ang:true,lx:.9,m:'smile'}});if(!d)tray3(180,880,3,.9,{z:-60});else for(let i=0;i<3;i++)croissant3(180+(i-1)*90*fall,880+fall*fall*520,.56,{z:-60,r:fall*5+i})},{yaw:-.05});
 bubble(t,{it:'Non ho *capito.',en:"I didn't understand.",a,b:L-.2,out:e('n11')-.15,x:540,y:470,tx:560,ty:640,size:104,es:50,maxw:900})}
function s12(t){const a=e('n11'),L=z('n11'),k=seg(t,a-.2,L+.4);cam(540,930,1.02+.06*k,()=>{bg('#5fc400','#9be22e','#e6ff9a');rays(540,1100,1800,20,t*.2,'rgba(255,255,255,.15)');halo(540,1050,600,'rgba(255,255,255,.5)');floor3('#8a3bff',{tile:'#7a2ff0',size:3.4,r:.35});stage3(540,'#ff6fa8',3.6);
  snail3(lerp(260,520,k),1400,2.4,{z:80});
  fox(t,{x:lerp(760,1000,seg(t,a+.6,L)),y:1400,s:1.0,z:-60,walk:t*16,tilt:.18,flip:true,lh:[-100,-660],rh:[100,-660],f:{wide:true,open:.8,sweat:true,lx:.6}})},{pitch:.1});
 tag('SLOW VERSION',540,430,t,a+.3,{bg:'#fff',col:'#5a1fd6',size:76,r:.04})}
function s13(t){const a=e('c2'),L=z('c2'),rep=L+.25,k=seg(t,a,L);cam(lerp(640,700,k),870,1.08+.04*k,()=>{lobby(t,{dx:660,bx:840});clock3(230,560,70,t>rep?600:630,{z:-500});
  clerk3(t,{x:1080,lh:[-96,-330],rh:t>rep?[140,-640]:[96,-330],f:{lx:-.8,m:'smile',happy:t>L-.4,open:t>rep&&t<rep+.6?.35:0}});
  you(t,{x:540,y:1400,s:1.08,z:110,hat:true,camera:false,rh:[180,-460,60],lh:[-104,-400],f:{open:mouth('c2',t),m:'smile',lx:.8,brow:.5,happy:t>rep+.2}});
  fox(t,{x:lerp(170,-260,eo(seg(t,L-.2,L+.5))),y:1400,s:.94,z:-160,walk:t>L-.2?t*16:undefined,lh:[-100,-620],rh:[100,-620],f:{sad:true,m:'sad',sweat:true,lx:-.6}});confetti3(t,rep,760,880,36)},{yaw:-.04});
 bubble(t,{it:'Può parlare più *lentamente, per favore?',en:'Can you speak more slowly, please?',a,b:L-.3,out:rep-.02,x:540,y:500,tx:560,ty:660,size:72,es:40,maxw:920});
 bubble(t,{it:'Dalle *7 alle *10.',en:'From 7 to 10.',a:rep,b:rep+.4,out:99,x:560,y:470,tx:900,ty:650,size:100,es:46,col:'#0A8FA0'})}
function s14(t){const a=e('n12')-.2,sad=t>=e('n13')+.7;cam(540,960,1+.03*seg(t,a,TL.T),()=>{bg('#2a2ae6','#8a3bff','#ff5bd0');rays(540,1130,1900,22,t*.18,'rgba(255,255,255,.16)');halo(540,1080,620,'rgba(255,220,250,.7)');floor3('#ff6fd0',{tile:'#ff55c4',size:3.4,r:.35});stage3(540,'#ffd23d',2.9);
  fox(t,{x:540,y:1400,s:.86,af:true,lh:[-176,-560+wob(t,10)*12],rh:[176,-560-wob(t,10)*12],f:sad?{m:'sad',sad:true,lx:wob(t,3)*.6,sweat:true}:{ang:true,lx:wob(t,2)*.6,m:'smile'}});bell3(860,1400,1.6,{z:60});for(let i=0;i<5;i++)croissant3(i%2?930-i*8:120+i*14,900+i*80+wob(t,2,i)*16,.55,{z:-60,r:t*1.5+i})});
 T('SAVE THESE TWO',520,312,64,'#fff',{st:INK,lw:14});
 at(520,440,pop(t,a+.25,.3),-.012,()=>{glow('#000',26);rr(-420,-64,840,128,30,'#fffdf6',0);noglow();T('Non ho capito.',0,-20,60,INK);T("I didn't understand.",0,34,34,'#C21F55',{w:700})});
 at(520,625,pop(t,a+.5,.3),.012,()=>{glow('#000',26);rr(-420,-88,840,176,30,'#fffdf6',0);noglow();T('Può parlare più lentamente,',0,-48,48,INK);T('per favore?',0,4,48,INK);T('Can you speak more slowly, please?',0,56,32,'#C21F55',{w:700})});
 at(520,1250,pop(t,a+.7,.3)*(1+.02*wob(t,8)),0,()=>{glow('#000',26);rr(-420,-58,840,116,58,INK,0);noglow();T('FOLLOW @italianbeforeitaly',0,3,48,'#fff')});
 c.globalAlpha=seg(t,a+1,a+1.4);T('Italian: Pietro, a native speaker. English: AI voice.',520,1455,27,'#fff',{w:700,st:INK,lw:8});c.globalAlpha=1}
/* Cover: essentials inside y 420 to 1500. */
function cover(){const t=1.05;NOW=0;cam(540,960,1,()=>{bg('#ff5a00','#ff8a1f','#ffc24e');for(let i=0;i<5;i++)beam(540,900,PI+(-1.1+i*.5),170,1400,'rgba(255,250,200,.3)');halo(560,1000,560,'rgba(255,255,255,.8)');floor3('#19c2b4',{tile:'#12a89c',size:3.4,r:.35});
  fox(t,{x:560,y:1590,s:1.12,z:-60,nolegs:true,lh:[-200,-560],rh:[200,-590],f:{ang:true,lx:-.15,ly:.1}});tray3(560,1430,5,1.4,{z:60});bell3(180,1400,1.8,{z:120})},{pitch:.15,still:true});
 cam(540,960,1,()=>{text3("Didn't",540,500,140,'#ffffff',{z:220});text3('catch that?',540,640,130,'#ffd21f',{z:220})},{still:true,pitch:-.05,floor:false})}
function episode(){return{shots:[[0,s1],[e('n2')-.1,s2,'tail'],[e('n3')-.18,s3,'l'],[e('n4')-.12,s4,'zoom'],[e('n5')-.1,s5,'cut'],[e('n6')-.15,s6,'u'],[e('n7')-.14,s7,'tail'],[e('n8')-.12,s8,'l'],[e('n9')-.2,s9,'iris'],[e('n10')-.35,s10,'cut'],[e('c1')-.14,s11,'l'],[e('n11')-.2,s12,'zoom'],[e('c2')-.14,s13,'u'],[e('n12')-.2,s14,'iris']],
 caps:{n2:"I wouldn't *touch your *plate.",n3:"I'd make you too *shy to say *three *words.",n4:'The clerk tells you breakfast hours. *Fast.',n5:'You catch *one *word. Maybe.',n6:'Asking feels *awkward. So you say, *perfect!',n7:'Next morning, you stroll down at *ten *thirty.',n8:'Breakfast ended at ten. The last croissant? *Mine.',n9:'Nobody lied. Asking again is *polite.',n10:'Want to *beat me? *Three *words.',n11:'Then ask for the *slow *version.',n12:'Follow *Italian *Before *Italy,',n13:'for the lines I hope you *never *learn.'},
 capOpt:{n12:{y:1375,n:4},n13:{y:1375,n:4}},
 meter:{label:'CROISSANTS I STOLE',from:e('n4')-.1,to:e('n12')-.2,v0:.2,steps:[[e('n6')+1.6,.4,.4],[e('n8')+.3,1,1.2],[z('c2')+.2,0,.5]],read:v=>String(Math.round(v*5))},
 handleUntil:e('n12')-.2,cover}}
