/* 2 Jan 2027, 12:35: the Fox gets the last warm bag of chestnuts because you translate "I am cold" word for word. Ho freddo / Oggi fa molto freddo. Real 3D. */
const lady=(t,o)=>castagnara3(t,o);
const shiver=(t,k=1)=>wob(t,22)*.025*k;
function cartScene(t,o={}){snowtown3(t,o.wall||'#2a3bff',o.floor||'#e8f6ff');cart3(t,o.cx||760,o.cz||-160);snow3(t,30,-80)}
function s1(t){const L=z('n1'),h=t>L-.4;cam(lerp(540,560,seg(t,0,L)),lerp(950,935,seg(t,0,L)),1+.06*seg(t,0,L),()=>{bg('#00a6ff','#4fd2ff','#c8f4ff');for(let i=0;i<6;i++)beam(780,880,PI+(-1.2+i*.48)+wob(t,.6,i)*.08,170,1300,'rgba(255,255,255,.28)');halo(780,960,520,'rgba(255,255,255,.7)');
  floor3('#ff5fa8',{tile:'#ff4a9a',size:3.4,r:.4});stage3(790,'#ffd23d',3.0,{z:-80});snow3(t,34,-40);
  fox(t,{x:800,y:1400,s:1.02,z:-60,lh:[-130,-470,70],rh:[170,-560],f:{open:h?.7:0,ang:true,lx:-.7,ly:.2,happy:h}});bag3(640,1010,1.0,{z:90,steam:t,r:-.2});
  you(t,{x:270,y:1400,s:.98,z:40,hat:true,camera:true,tilt:shiver(t),lh:[-70,-470,90],rh:[70,-470,90],f:{wide:true,lx:.8,ly:-.2,m:'wob',sweat:true}});ice3(270,1400,240,lerp(20,120,seg(t,0,L)),{z:40})},{pitch:.15});
 cam(540,960,1,()=>{const w=timed('If I wanted you to *freeze in *Italy,',e('n1'),L-.25),on=k=>seg(t,w[k].t-.05,w[k].t+.08),S=(txt,x,y,s,k,col)=>text3(txt,x,y-8*Math.sin(on(k)*PI),s,on(k)>.5&&col?col:'#ffffff',{z:250,each:()=>({s:1+.1*Math.sin(on(k)*PI)})});
  S('If I wanted you',540,300,78,0);S('to freeze',540,415,132,4,YL);S('in Italy,',540,540,96,6)},{still:true,pitch:-.05,floor:false,dof:0})}
function s2(t){const a=e('n2'),X=z('n2')-.12,hit=t>X,k=io(seg(t,a,a+.7));cam(lerp(600,560,seg(t,a-.2,X)),900,1.05+.08*eo(seg(t,X,X+.12)),()=>{bg('#ff3a6e','#ff7aa0','#ffd0dc');halo(300,760,520,'rgba(255,255,255,.55)');floor3('#fff3c4',{tile:'#ffe08a',size:3.2,r:.4});snow3(t,20,-300);
  you(t,{x:330,y:1400,s:1.04,hat:false,camera:false,lh:[-110,-300],rh:[110,-300],f:hit?{wide:true,lx:1,m:'o'}:{lx:.6,m:'smile',happy:true}});
  fox(t,{x:lerp(760,850,k),y:1400,s:1.05,z:20,lh:[-130,lerp(-520,-600,k),60],rh:[130,-470],f:hit?{wide:true,lx:-.5,m:'smile'}:{ang:true,lx:-.8,m:'smile'},hold:(l,r)=>coat3(l.x,l.y-10,1.1*l.s,{z:l.z+50,col:'#ffd21f',r:.1+wob(t,3)*.05})})});
 cross(740,1060,120,t,X);tag('TOO OBVIOUS',540,430,t,X+.06,{bg:'#ff3a2b',col:'#fff',size:84,r:-.05})}
function s3(t){const a=e('n3'),L=z('n3');cam(560,900,1.03+.06*seg(t,a,L),()=>{bg('#6a12d6','#9a3bff','#d8a8ff');for(let i=0;i<5;i++)beam(540,200,-.6+i*.3,150,1500,'rgba(255,240,180,.16)');halo(560,980,600,'rgba(255,220,120,.45)');floor3('#7a2ff0',{tile:'#6a22e0',size:3.4,r:.3});stage3(560,'#7fe0ff',4.2);
  you(t,{x:330,y:1400,s:1.05,hat:true,camera:false,tilt:shiver(t),lh:[-96,-330],rh:[120,-520,60],f:{lx:.6,m:'smile',happy:t>a+1.2}});
  fox(t,{x:870,y:1400,s:1.06,flip:true,tilt:.08,lh:[-120,-330],rh:[150,-560,60],f:{ang:true,lx:-.8,m:'smile',open:.2+.25*wob(t,14)}});
  ['I','AM','COLD'].forEach((w,i)=>{const q=pop(t,a+.6+i*.2);if(q>0)text3(w,590,[720,860,1000][i]+wob(t,3,i)*10,110*q,['#ffd21f','#7fe0ff','#ffffff'][i],{z:300,r:wob(t,2,i)*.08})})});
 tag('3 WORDS',540,430,t,a+.4,{bg:YL,size:72,r:.04})}
function s4(t){const a=e('n4'),b=e('c1'),L=z('c1'),k=seg(t,a-.1,L);cam(lerp(560,600,k),890,1.02+.05*k,()=>{cartScene(t,{cx:600});
  lady(t,{x:860,y:1400,z:20,s:1.05,lh:[-130,t>b-.2?-520:-330,60],rh:[120,-330],f:{open:mouth('c1',t),lx:-.8,m:'smile',happy:t<b}});bag3(880,1060,.9,{z:-40,steam:t});
  you(t,{x:330,y:1400,s:1.06,z:100,hat:true,camera:true,tilt:shiver(t,1.4),lh:[-70,-470,90],rh:[70,-470,90],f:{wide:t>b,lx:.9,m:'wob',sweat:true}});
  fox(t,{x:lerp(-140,60,eo(seg(t,a+.4,a+1))),y:1400,s:.96,z:-120,tilt:-.1,lh:[-96,-330],rh:[150,-520],f:{ang:true,lx:.9,m:'smile'}})},{yaw:-.05});
 tag('KIND',570,760,t,a+1.2,{bg:'#fff',col:'#2f6bff',size:54,r:.05});
 bubble(t,{it:'Hai *freddo?',en:'Are you cold?',a:b,b:L-.1,out:e('n5')-.1,x:620,y:470,tx:800,ty:640,size:108,es:46,maxw:800})}
function s5(t){const a=e('n5'),ww=a+1.0,L=z('n5');cam(560,900,1.04+.05*seg(t,a,L),()=>{cartScene(t,{cx:820});
  lady(t,{x:860,y:1400,z:-40,s:1.0,lh:[-96,-330],rh:[96,-330],f:{lx:-.8,m:'smile'}});
  you(t,{x:400,y:1400,s:1.1,z:110,hat:true,camera:true,tilt:shiver(t),rh:[190,-560,60],lh:[-96,-330],f:{happy:t>ww,m:'smile',lx:.8,brow:.6}})},{yaw:.05});
 tag('WORD FOR WORD',330,1200,t,a+1.5,{bg:YL,size:58,r:-.04});
 bubble(t,{it:'Sono *freddo!',en:'(I am cold... word for word)',a:ww,b:ww+.6,out:e('n6')-.1,x:520,y:470,tx:470,ty:650,size:110,es:38,maxw:800})}
function s6(t){const a=e('n6'),L=z('n6'),k=eo(seg(t,a+.4,a+1.0));cam(540,920,1.02+.05*seg(t,a,L),()=>{bg('#00b894','#3fe0b8','#c8ffe8');rays(540,1000,1800,18,t*.25,'rgba(255,255,255,.14)');halo(380,1000,560,'rgba(255,255,255,.5)');floor3('#ffd24d',{tile:'#ffc22a',size:3.4,r:.35});stage3(330,'#7fe0ff',2.6);
  you(t,{x:330,y:1400,s:1.0,z:0,hat:true,camera:false,lh:[-130,-330],rh:[130,-330],f:{ang:true,m:'flat',lx:.2,brow:-1}});if(k>0)ice3(330,1400,300,480*k,{z:0});
  lady(t,{x:800,y:1400,s:1.05,z:40,lh:[-140,-600],rh:[120,-330],f:{wide:true,m:'o',lx:-.8,ly:-.2}});for(let i=0;i<3;i++){const q=pop(t,a+.8+i*.2);if(q>0)tile3(700+i*95,640-i*50+wob(t,3,i)*8,.75*q,'?',{col:['#ffd21f','#ff8fb8','#ffffff'][i],z:120,r:wob(t,2,i)*.2})}},{pitch:.06});
 tag('A COLD PERSON?',540,430,t,a+1.4,{bg:'#fff',col:'#0a8f7a',size:70,r:-.03})}
function s7(t){const a=e('n7'),L=z('n7'),grab=a+1.2,k=eo(seg(t,grab-.3,grab+.3));cam(lerp(600,640,seg(t,a,L)),890,1.03+.06*seg(t,a,L),()=>{cartScene(t,{wall:'#ff6a00',floor:'#fff3e0'});
  lady(t,{x:880,y:1400,z:-60,s:1.0,lh:[-96,-330],rh:[96,-330],f:{wide:true,m:'o',lx:-.2,ly:-.4}});
  you(t,{x:260,y:1400,s:1.02,z:60,hat:true,camera:true,tilt:shiver(t,1.6),lh:[-70,-470,90],rh:[70,-470,90],f:{sad:true,m:'sad',lx:.8,sweat:true}});
  fox(t,{x:lerp(720,600,k),y:1400,s:1.06,z:90,lh:[-96,-330],rh:[lerp(150,120,k),lerp(-640,-560,k),80],f:{happy:t>grab,lx:t>grab?-.3:.7,m:'smile',ang:t<grab},hold:(l,r)=>{if(t>grab-.1)bag3(r.x,r.y+20,1.0*r.s,{z:r.z+40,steam:t,r:.2})}});if(t<grab-.1)bag3(760,1030,.9,{z:-40,steam:t})},{yaw:.04});
 stat('WARM BAGS LEFT',t>grab?'0':'1',800,385,t,a+.3,{bump:grab})}
function s8(t){const a=e('n8'),mid=a+1.35,k=io(seg(t,a+.2,a+.6));cam(540,900,1.02+.06*k,()=>{bg('#0a3cff','#2f7bff','#9ad0ff');for(let i=0;i<7;i++)beam(540,300,-1.3+i*.43+wob(t,.7,i)*.05,160,1300,'rgba(255,255,200,.25)');floor3('#2f6bff',{tile:'#2a5ee8',size:3.4,r:.35});snow3(t,18,-400);
  board3('sono',290,1000,360,220,(w,h)=>{c.fillStyle=CRM;c.fillRect(0,0,w,h);T('SONO freddo',w/2,80,46,'#9a8aa8');T('I am cold',w/2,150,32,'#9a8aa8',{w:700})},{z:100,turn:.12,frame:'#c9b8d8'});
  board3('ho',790,1000,360,220,(w,h)=>{c.fillStyle=CRM;c.fillRect(0,0,w,h);T('HO freddo',w/2,80,50,'#0A8A62');T('I have cold',w/2,150,32,FX,{w:700})},{z:100+120*pop(t,mid),turn:-.12,frame:'#ffd21f'});box3(790,1330,30,200,30,'#ff9d1f',{z:90});box3(290,1330,30,200,30,'#c9b8d8',{z:90});
  fox(t,{x:540,y:1400,s:.95,z:-220,halo:true,lh:[-180,-520],rh:[180,-520],eR:1,f:{happy:true,lx:.4,m:'smile'}})});
 cross(290,1000,110,t,a+.9);tag('YOU HAVE COLD',540,420,t,mid+.1,{bg:YL,size:70,r:-.03})}
function s9(t){const a=e('n9')-.35,r=t<a+.72;if(r){const u=seg(t,a,a+.72);u<.5?s7(lerp(z('n7'),e('n7')-.05,u*2)):s5(lerp(z('n5'),e('n5'),(u-.5)*2));c.fillStyle='rgba(51,16,63,.25)';c.fillRect(0,0,W,H);for(let i=0;i<9;i++){const y=(rnd(i+Math.floor(t*30))*H);c.fillStyle='rgba(255,255,255,.35)';c.fillRect(0,y,W,5+rnd(i)*16)}at(540,900,1+wob(t,20)*.03,0,()=>{for(const q of[-90,50])po([[q+70,-80],[q+70,80],[q-50,0]],'#fff',0)});return}
 cam(600,900,1.05+.08*seg(t,a+.7,z('n9')),()=>{cartScene(t,{cx:700});fox(t,{x:870,y:1400,s:1.08,z:60,af:true,lh:[70,-430,95],rh:[-70,-400,105],f:{wide:true,lx:-.6,m:'wob',sweat:true},tilt:.05});you(t,{x:360,y:1400,s:1.04,z:110,hat:true,camera:true,lh:[-96,-300],rh:[96,-300],f:{brow:1,lx:.8,m:'smirk'}})});tag('HOW TO BEAT ME',540,420,t,a+.8,{bg:YL,size:80,r:-.03})}
function s10(t){const a=e('c2'),L=z('c2'),give=L+.15,k=eo(seg(t,give,give+.6));cam(620,890,1.04+.05*seg(t,a,L+.5),()=>{cartScene(t,{wall:'#00a6ff'});
  lady(t,{x:840,y:1400,z:0,s:1.05,lh:[-96,-330],rh:[lerp(96,-180,k),lerp(-330,-520,k),lerp(0,90,k)],f:{happy:t>L,lx:-.8,m:'smile'},hold:(l,r)=>{if(t>give)bag3(r.x,r.y+20,1.05*r.s,{z:r.z+40,steam:t})}});if(t<=give)bag3(860,1030,.9,{z:-40,steam:t});
  you(t,{x:430,y:1400,s:1.08,z:110,hat:true,camera:false,tilt:shiver(t,1-k),rh:[180,-460,60],lh:[-104,-400],f:{open:mouth('c2',t),m:'smile',lx:.8,happy:t>give+.3}});
  fox(t,{x:150,y:1400,s:.94,z:-150,lh:[-90,-640],rh:[90,-640],f:{wide:true,open:.8,lx:.6,sweat:true}})},{yaw:-.05});
 bubble(t,{it:'Ho *freddo.',en:"I'm cold.",a,b:L-.2,out:e('n10')-.15,x:560,y:470,tx:470,ty:650,size:120,es:50,maxw:800})}
function s11(t){const a=e('n10'),L=z('n10'),k=seg(t,a-.2,L+.3);cam(540,930,1.02+.05*k,()=>{bg('#ff8a00','#ffb300','#fff1a8');rays(540,700,1800,20,t*.2,'rgba(255,255,255,.18)');halo(540,760,560,'rgba(255,255,255,.55)');floor3('#19c2b4',{tile:'#12a89c',size:3.4,r:.35});snow3(t,40,-200);
  put('cloud',()=>{const q=grp();for(let i=0;i<6;i++)q.add(mesh(G.ball(),mat('#ffffff',{r:.6}),{p:[(i-2.5)*.75,Math.sin(i*1.7)*.25,0],s:.75+.2*(i%2)}));return q},540+wob(t,.5)*20,780,{z:-100,s:1.5});
  text3('FA',540,520,160,'#ffffff',{z:120,r:wob(t,2)*.04});
  fox(t,{x:820,y:1400,s:.98,z:40,flip:true,lh:[-120,-560],rh:[120,-560],f:{sad:true,m:'sad',sweat:true,lx:-.4}});you(t,{x:280,y:1400,s:1.0,z:40,hat:true,camera:true,lh:[-120,-600],rh:[120,-330],f:{happy:true,m:'smile',lx:.6,ly:-.5}})},{pitch:.06});
 tag('FA = IT DOES / IT MAKES',540,1180,t,a+1.6,{bg:'#fff',col:'#E8186A',size:54,r:-.03})}
function s12(t){const a=e('c3'),L=z('c3'),fr=eo(seg(t,L-.4,L+.2));cam(600,890,1.05+.04*seg(t,a,L),()=>{cartScene(t,{wall:'#8a2be2',floor:'#f2e8ff'});
  lady(t,{x:880,y:1400,z:-20,s:1.02,lh:[-96,-330],rh:[120,-600],f:{happy:t>L-.3,lx:-.8,m:'smile'}});
  you(t,{x:480,y:1400,s:1.08,z:110,hat:true,camera:false,rh:[180,-460,60],lh:[-100,-420],f:{open:mouth('c3',t),m:'smile',lx:.8,brow:.5},hold:(l,r)=>bag3(l.x,l.y+20,1.0*l.s,{z:l.z+40,steam:t})});
  fox(t,{x:160,y:1400,s:.92,z:-120,lh:[-100,-520],rh:[100,-520],f:{wide:true,sweat:true,m:'wob',lx:.5}});if(fr>0)ice3(160,1400,260,500*fr,{z:-120})},{yaw:-.04});
 bubble(t,{it:'Oggi fa molto *freddo.',en:"It's very cold today.",a,b:L-.2,out:e('n11')-.15,x:560,y:470,tx:560,ty:650,size:96,es:46,maxw:900})}
function s13(t){const a=e('n11')-.2,sad=t>=e('n12')+.7;cam(540,960,1+.03*seg(t,a,TL.T),()=>{bg('#1a2ae6','#4f7bff','#9ad0ff');rays(540,1130,1900,22,t*.18,'rgba(255,255,255,.16)');halo(540,1080,620,'rgba(220,240,255,.7)');floor3('#ff6fd0',{tile:'#ff55c4',size:3.4,r:.35});stage3(540,'#ffd23d',2.9);snow3(t,30,-200);
  fox(t,{x:540,y:1400,s:.86,af:true,lh:[-176,-560+wob(t,10)*12],rh:[176,-560-wob(t,10)*12],f:sad?{m:'sad',sad:true,lx:wob(t,3)*.6,sweat:true}:{ang:true,lx:wob(t,2)*.6,m:'smile'}});bag3(860,1400,1.3,{z:60,steam:t})});
 T('SAVE THESE TWO',520,312,64,'#fff',{st:INK,lw:14});
 at(520,440,pop(t,a+.25,.3),-.012,()=>{glow('#000',26);rr(-420,-64,840,128,30,'#fffdf6',0);noglow();T('Ho freddo.',0,-20,60,INK);T("I'm cold. (your body)",0,34,34,'#C21F55',{w:700})});
 at(520,610,pop(t,a+.5,.3),.012,()=>{glow('#000',26);rr(-420,-64,840,128,30,'#fffdf6',0);noglow();T('Oggi fa molto freddo.',0,-20,56,INK);T("It's very cold today. (the weather)",0,34,32,'#C21F55',{w:700})});
 at(520,1250,pop(t,a+.7,.3)*(1+.02*wob(t,8)),0,()=>{glow('#000',26);rr(-420,-58,840,116,58,INK,0);noglow();T('FOLLOW @italianbeforeitaly',0,3,48,'#fff')});
 c.globalAlpha=seg(t,a+1,a+1.4);T('Italian: Pietro, a native speaker. English: AI voice.',520,1455,27,'#fff',{w:700,st:INK,lw:8});c.globalAlpha=1}
function cover(){const t=1.0;NOW=0;cam(540,960,1,()=>{bg('#00a6ff','#4fd2ff','#c8f4ff');for(let i=0;i<5;i++)beam(540,900,PI+(-1.1+i*.5),170,1400,'rgba(255,255,255,.3)');halo(560,1000,560,'rgba(255,255,255,.8)');floor3('#ff5fa8',{tile:'#ff4a9a',size:3.4,r:.4});snow3(t,30,-100);
  fox(t,{x:600,y:1590,s:1.12,z:-60,nolegs:true,lh:[-200,-560],rh:[200,-590],f:{ang:true,lx:-.15,ly:.1}});bag3(280,1400,1.6,{z:120,steam:t})},{pitch:.15,still:true});
 cam(540,960,1,()=>{text3('I am',540,500,140,'#ffffff',{z:220});text3('cold?',540,650,150,'#ffd21f',{z:220})},{still:true,pitch:-.05,floor:false})}
function episode(){return{shots:[[0,s1],[e('n2')-.1,s2,'tail'],[e('n3')-.18,s3,'l'],[e('n4')-.12,s4,'zoom'],[e('n5')-.15,s5,'u'],[e('n6')-.12,s6,'iris'],[e('n7')-.14,s7,'tail'],[e('n8')-.2,s8,'l'],[e('n9')-.35,s9,'cut'],[e('c2')-.14,s10,'l'],[e('n10')-.2,s11,'zoom'],[e('c3')-.14,s12,'u'],[e('n11')-.2,s13,'iris']],
 caps:{n2:"I wouldn't *steal your *coat.",n3:"I'd let you *translate three little words.",n4:"You're *shivering. The chestnut lady is *kind.",n5:'So you translate. *I *am *cold. Word for word.',n6:"To her, that can sound like you're a *cold *person.",n7:'While she blinks, the last warm bag? *Mine.',n8:"In Italian, you don't *be cold. You *have cold.",n9:'Want to *beat me? Say you *have it.',n10:'Then blame the *weather. In Italian, it *does the cold.',n11:'Follow *Italian *Before *Italy,',n12:'for the lines I hope you *never *learn.'},
 capOpt:{n11:{y:1375,n:4},n12:{y:1375,n:4}},
 meter:{label:'HOW COLD YOU ARE',from:e('n4')-.1,to:e('n11')-.2,v0:.2,steps:[[e('n5')+2,.5,.4],[e('n7')+1.3,1,1],[z('c2')+.3,0,.6]],read:v=>String(Math.round(12-20*v))+'°C'},
 handleUntil:e('n11')-.2,cover}}
