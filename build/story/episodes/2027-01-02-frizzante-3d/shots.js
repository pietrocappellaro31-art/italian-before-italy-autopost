/* 2 Jan 2027, 19:05: "Naturale o frizzante?" is a this-or-that question; answer "Sì!" and the kind waiter has to guess, and the Fox gets your crust. Real 3D. */
function room(t,o={}){pizzeria3(t,o.wall||'#0a9a52');ptable3(o.tx||560,FY,60);pizza3(o.tx||560,1143,.95,{z:70,crust:o.crust})}
const seated=(t,o)=>you(t,{x:330,y:1400,z:-40,s:1.02,hat:false,camera:false,...o});
function s1(t){const L=z('n1'),h=t>L-.4;cam(lerp(540,560,seg(t,0,L)),lerp(950,935,seg(t,0,L)),1+.06*seg(t,0,L),()=>{bg('#ff2a1a','#ff6a3d','#ffc2a0');for(let i=0;i<6;i++)beam(760,880,PI+(-1.2+i*.48)+wob(t,.6,i)*.08,170,1300,'rgba(255,250,200,.28)');halo(760,950,520,'rgba(255,255,255,.65)');
  floor3('#18c08f',{tile:'#12a87c',size:3.4,r:.4});stage3(780,'#ffd23d',3.0,{z:-80});
  fox(t,{x:790,y:1400,s:1.02,z:-60,lh:[-150,-520,70],rh:[170,-470,70],f:{open:h?.7:0,ang:true,lx:-.7,ly:.2,happy:h},hold:(l,r)=>{bottle3(l.x-10,l.y+60,.9*l.s,{z:l.z+40,kind:'nat',r:.2});bottle3(r.x+10,r.y+60,.9*r.s,{z:r.z+40,kind:'fizz',r:-.2})}});
  you(t,{x:250,y:1400,s:.98,z:40,hat:false,camera:false,lh:[-110,-300],rh:[150,-420,80],f:{happy:true,m:'smile',lx:.6},hold:(l,r)=>pizza3(r.x,r.y-10,.7,{z:r.z+30,r:-.5})})},{pitch:.15});
 cam(540,960,1,()=>{const w=timed('One question, and your *pizza *night is *mine.',e('n1'),L-.25),on=k=>seg(t,w[k].t-.05,w[k].t+.08),S=(txt,x,y,s,k,col)=>text3(txt,x,y-8*Math.sin(on(k)*PI),s,on(k)>.5&&col?col:'#ffffff',{z:250,each:()=>({s:1+.1*Math.sin(on(k)*PI)})});
  S('One question,',540,300,84,0);S('your pizza night',540,410,100,4,YL);S('is mine.',540,525,110,6,YL)},{still:true,pitch:-.05,floor:false,dof:0})}
function s2(t){const a=e('n2'),X=z('n2')-.12,hit=t>X,k=io(seg(t,a,a+.7));cam(lerp(600,560,seg(t,a-.2,X)),900,1.05+.08*eo(seg(t,X,X+.12)),()=>{bg('#00a6c8','#3fd6e8','#c8f8ff');halo(560,760,520,'rgba(255,255,255,.55)');floor3('#ffd24d',{tile:'#ffc22a',size:3.2,r:.4});
  ptable3(560,FY,60);pizza3(560,1143,1.0,{z:70});
  you(t,{x:250,y:1400,s:1.02,hat:false,camera:false,lh:[-110,-300],rh:[110,-300],f:hit?{wide:true,lx:1,m:'o'}:{lx:.8,m:'smile',happy:true}});
  fox(t,{x:lerp(900,820,k),y:1400,s:1.05,z:20,lh:[lerp(-100,-260,k),-470,70],rh:[130,-470],f:hit?{wide:true,lx:-.5,m:'smile'}:{ang:true,lx:-.8,m:'smile'}})});
 cross(560,1110,120,t,X);tag('TOO OBVIOUS',540,430,t,X+.06,{bg:'#ff3a2b',col:'#fff',size:84,r:-.05})}
function s3(t){const a=e('n3'),L=z('n3'),k=seg(t,a,L);cam(560,900,1.03+.06*k,()=>{bg('#5fc400','#9be22e','#e6ff9a');rays(540,1000,1800,18,t*.3,'rgba(255,255,255,.15)');halo(540,980,600,'rgba(255,255,255,.5)');floor3('#ff5fa8',{tile:'#ff4a9a',size:3.4,r:.35});stage3(540,'#2f6bff',3.6);
  bottle3(400,1400,2.0*pop(t,a+.2,.3),{z:40,kind:'nat',turn:t*1.2});bottle3(680,1400,2.0*pop(t,a+.4,.3),{z:40,kind:'fizz',turn:-t*1.2});
  fox(t,{x:870,y:1400,s:.98,z:-160,flip:true,tilt:.06,lh:[-120,-560],rh:[150,-330],f:{ang:true,lx:-.8,m:'smile',open:.2+.25*wob(t,14)}})});
 tag('THE WATER QUESTION',540,430,t,a+.9,{bg:'#fff',col:'#0A5CE8',size:64,r:.03})}
function s4(t){const a=e('n4'),b=e('c1'),L=z('c1'),k=seg(t,a-.1,L),up=eo(seg(t,b-.3,b+.1));cam(lerp(560,600,k),890,1.02+.05*k,()=>{room(t);
  seated(t,{lh:[-96,-330],rh:t>a+.9&&t<b?[150,-470,70]:[96,-330],f:{happy:t<b,m:'smile',lx:.8}});
  waiter3(t,{x:830,y:1400,z:-20,lh:[-140,lerp(-330,-560,up),60],rh:[140,lerp(-330,-560,up),60],f:{open:mouth('c1',t),lx:-.8,m:'smile'},hold:(l,r)=>{if(up>0){bottle3(l.x,l.y+50,.85*l.s,{z:l.z+40,kind:'nat'});bottle3(r.x,r.y+50,.85*r.s,{z:r.z+40,kind:'fizz'})}}});
  fox(t,{x:lerp(-160,40,eo(seg(t,b,b+.6))),y:1400,s:.94,z:-160,tilt:-.1,lh:[-96,-330],rh:[150,-520],f:{ang:true,lx:.9,m:'smile'}})},{yaw:-.05});
 tag('NAILED IT',330,760,t,a+.9,{bg:YL,size:60,r:-.05});
 bubble(t,{it:'Naturale o *frizzante?',en:'Still or sparkling?',a:b,b:L-.2,out:e('n5')-.1,x:580,y:470,tx:800,ty:640,size:100,es:46,maxw:880})}
function s5(t){const a=e('n5'),yes=z('n5')-.55;cam(580,900,1.04+.05*seg(t,a,z('n5')),()=>{room(t,{wall:'#ff8a00'});
  seated(t,{lh:[-96,-330],rh:t>yes?[150,-600,60]:[96,-330],tilt:t>yes?wob(t,10)*.04:0,f:{happy:t>yes,m:'smile',lx:.8}});
  waiter3(t,{x:830,y:1400,z:-20,lh:[-140,-560,60],rh:[140,-560,60],f:t>yes?{wide:true,m:'o',lx:-.8}:{lx:-.8,m:'smile'},hold:(l,r)=>{bottle3(l.x,l.y+50,.85*l.s,{z:l.z+40,kind:'nat'});bottle3(r.x,r.y+50,.85*r.s,{z:r.z+40,kind:'fizz'})}});
  if(t>yes+.3)for(let i=0;i<2;i++)tile3(780+i*110,620-i*40+wob(t,3,i)*8,.7*pop(t,yes+.3+i*.15),'?',{col:['#ffd21f','#ff8fb8'][i],z:160,r:wob(t,2,i)*.2})},{yaw:.04});
 tag('THIS OR THAT?',540,1200,t,a+.5,{bg:'#fff',col:'#ff6a00',size:60,r:.03});
 bubble(t,{it:'*Sì!',en:'Yes!',a:yes,b:yes+.2,out:e('n6')-.1,x:400,y:480,tx:360,ty:660,size:130,es:44})}
function s6(t){const a=e('n6'),g=a+1.4,k=eo(seg(t,g-.2,g+.4));cam(560,900,1.03+.06*seg(t,a,z('n6')),()=>{bg('#ff2f7e','#ff6fa8','#ffd0e4');rays(540,1000,1800,18,t*.25,'rgba(255,255,255,.14)');halo(540,980,560,'rgba(255,255,255,.5)');floor3('#7fe0ff',{tile:'#5fd0f8',size:3.4,r:.35});stage3(540,'#ffd23d',3.2);
  waiter3(t,{x:540,y:1400,z:20,s:1.1,lh:[-180,lerp(-520,-420,k),60],rh:[180,lerp(-520,-680,k),60],tilt:wob(t,3)*.06*(1-k),f:{lx:wob(t,2)*.8,ly:-.4,m:k>.5?'smile':'wob',happy:k>.9},hold:(l,r)=>{bottle3(l.x,l.y+50,.9*l.s,{z:l.z+40,kind:'nat'});bottle3(r.x,r.y+50,.9*r.s*(1+.2*k),{z:r.z+40,kind:'fizz'})}});if(k>.5)sparkle3(760,650,1,120)});
 tag('HE HAS TO GUESS',540,430,t,a+.4,{bg:'#fff',col:'#E8186A',size:66,r:-.03})}
function s7(t){const a=e('n7'),L=z('n7'),sn=a+1.0,grab=L-.9,k=eo(seg(t,grab-.3,grab+.2));cam(lerp(560,600,seg(t,a,L)),890,1.03+.06*seg(t,a,L),()=>{room(t,{wall:'#2a3bff',crust:t>grab});
  seated(t,{lh:[-96,-330],rh:[150,t>sn?-560:-470,70],tilt:t>sn&&t<sn+.5?-.15:0,f:t>sn?{wide:true,m:'o',sweat:true,lx:.3,ly:-.5}:{m:'smile',lx:.6},hold:(l,r)=>put('tumbler',()=>grp(mesh(G.turn([[0,0],[.42,0],[.5,1.2],[.46,1.2],[.38,.06],[0,.06]]),mat('#e8f6ff',{r:.05,op:.35,envMapIntensity:3,side:2}))),r.x,r.y+30,{z:r.z+40,s:.9})});fizz3(t,sn,380,760,18,80);
  fox(t,{x:lerp(900,690,k),y:1400,s:1.0,z:100,lh:[-96,-330],rh:[lerp(150,-120,k),-560,80],f:{happy:t>grab,lx:-.6,m:'smile',ang:t<grab},hold:(l,r)=>{if(t>grab)pizza3(r.x,r.y-10,.55,{z:r.z+40,r:-.6})}})},{yaw:.04});
 stat('PIZZA LEFT',t>grab?'0':'1',800,385,t,a+.3,{bump:grab})}
function s8(t){const a=e('n8'),mid=a+1.6;cam(540,900,1.02+.06*seg(t,a,z('n8')),()=>{bg('#8a2be2','#b36bff','#e6ccff');for(let i=0;i<7;i++)beam(540,300,-1.3+i*.43+wob(t,.7,i)*.05,160,1300,'rgba(255,255,200,.25)');floor3('#ffd24d',{tile:'#ffc22a',size:3.4,r:.35});
  bottle3(280,1400,1.6,{z:60,kind:'nat',turn:.3});bottle3(800,1400,1.6,{z:60,kind:'fizz',turn:-.3});
  fox(t,{x:540,y:1400,s:.9,z:-160,halo:true,lh:[-180,-520],rh:[180,-520],f:{happy:true,lx:.2,m:'smile'}})});
 tag('YES',540,1225,t,a+.9,{bg:'#fff',col:'#9a8aa8',size:60});cross(540,1225,80,t,a+1.0);
 tag('still',280,840,t,mid,{bg:'#2f6bff',col:'#fff',size:56,r:-.04});tag('sparkling',800,840,t,mid+.2,{bg:'#ff3a2b',col:'#fff',size:56,r:.04});
 tag('NOT YES OR NO',540,420,t,mid+.5,{bg:YL,size:72,r:-.03})}
function s9(t){const a=e('n9')-.35,r=t<a+.72;if(r){const u=seg(t,a,a+.72);u<.5?s7(lerp(z('n7'),e('n7')-.05,u*2)):s5(lerp(z('n5'),e('n5'),(u-.5)*2));c.fillStyle='rgba(51,16,63,.25)';c.fillRect(0,0,W,H);for(let i=0;i<9;i++){const y=(rnd(i+Math.floor(t*30))*H);c.fillStyle='rgba(255,255,255,.35)';c.fillRect(0,y,W,5+rnd(i)*16)}at(540,900,1+wob(t,20)*.03,0,()=>{for(const q of[-90,50])po([[q+70,-80],[q+70,80],[q-50,0]],'#fff',0)});return}
 cam(600,900,1.05+.08*seg(t,a+.7,z('n9')),()=>{room(t);fox(t,{x:870,y:1400,s:1.08,z:60,af:true,lh:[70,-430,95],rh:[-70,-400,105],f:{wide:true,lx:-.6,m:'wob',sweat:true},tilt:.05});seated(t,{lh:[-96,-330],rh:[96,-330],f:{brow:1,lx:.8,m:'smirk'}})});tag('HOW TO BEAT ME',540,420,t,a+.8,{bg:YL,size:80,r:-.03})}
function s10(t){const a=e('c2'),L=z('c2');cam(560,890,1.04+.05*seg(t,a,L),()=>{room(t,{wall:'#ff6a00'});
  seated(t,{lh:[-104,-400],rh:[180,-460,60],f:{open:mouth('c2',t),m:'smile',lx:.8,brow:.5}});
  waiter3(t,{x:830,y:1400,z:-20,lh:[-96,-330],rh:[120,-520],f:{lx:-.8,m:'smile',happy:t>L-.3}});
  fox(t,{x:1010,y:1400,s:.9,z:-260,lh:[-100,-620],rh:[100,-620],f:{wide:true,sweat:true,lx:-.6}})},{yaw:-.04});
 bubble(t,{it:"Un'acqua, per *favore.",en:'A water, please.',a,b:L-.2,out:e('c4')-.12,x:520,y:470,tx:380,ty:660,size:100,es:46,maxw:860})}
function s11(t){const a=e('c4'),L=z('c4');cam(600,890,1.04+.05*seg(t,a,L),()=>{room(t,{wall:'#00a6c8'});
  seated(t,{lh:[-96,-330],rh:[96,-330],f:{m:'smile',lx:.8,brow:.5}});
  waiter3(t,{x:830,y:1400,z:-20,lh:[-140,-560,60],rh:[140,-560,60],f:{open:mouth('c4',t),lx:-.8,m:'smile'},hold:(l,r)=>{bottle3(l.x,l.y+50,.85*l.s,{z:l.z+40,kind:'nat'});bottle3(r.x,r.y+50,.85*r.s,{z:r.z+40,kind:'fizz'})}});
  fox(t,{x:100,y:1400,s:.9,z:-220,lh:[-100,-520],rh:[100,-520],f:{ang:true,lx:.6,m:'smile'}})},{yaw:.04});
 bubble(t,{it:'Naturale o *frizzante?',en:'Still or sparkling?',a,b:L-.2,out:e('c3')-.1,x:580,y:470,tx:800,ty:640,size:100,es:46,maxw:880})}
function s12(t){const a=e('c3'),L=z('c3'),ok=L+.05;cam(580,890,1.05+.04*seg(t,a,L+.5),()=>{room(t,{wall:'#ff2f7e'});
  seated(t,{lh:[-104,-400],rh:[180,-460,60],f:{open:mouth('c3',t),m:'smile',lx:.8,happy:t>ok}});
  waiter3(t,{x:830,y:1400,z:-20,lh:[-96,-330],rh:[140,t>ok?-680:-560,60],f:{lx:-.8,m:'smile',happy:t>ok},hold:(l,r)=>bottle3(r.x,r.y+50,.9*r.s,{z:r.z+40,kind:'fizz'})});
  fox(t,{x:lerp(120,-260,eo(seg(t,ok,ok+.6))),y:1400,s:.9,z:-200,walk:t>ok?t*16:undefined,lh:[-100,-620],rh:[100,-620],f:{sad:true,m:'sad',sweat:true,lx:-.6}});confetti3(t,ok,560,800,36)},{yaw:-.04});
 bubble(t,{it:'*Frizzante, grazie.',en:'Sparkling, thanks.',a,b:L-.2,out:e('n10')-.15,x:520,y:470,tx:380,ty:660,size:100,es:46,maxw:860})}
function s13(t){const a=e('n10')-.2,sad=t>=e('n11')+.7;cam(540,960,1+.03*seg(t,a,TL.T),()=>{bg('#0a9a52','#2fd07a','#b8f7c8');rays(540,1130,1900,22,t*.18,'rgba(255,255,255,.16)');halo(540,1080,620,'rgba(255,255,220,.7)');floor3('#ff5a3d',{tile:'#ff4a2a',size:3.4,r:.35});stage3(540,'#ffd23d',2.9);
  fox(t,{x:540,y:1400,s:.8,af:true,lh:[-176,-560+wob(t,10)*12],rh:[176,-560-wob(t,10)*12],f:sad?{m:'sad',sad:true,lx:wob(t,3)*.6,sweat:true}:{ang:true,lx:wob(t,2)*.6,m:'smile'}});bottle3(190,1400,1.3,{z:60,kind:'nat'});bottle3(890,1400,1.3,{z:60,kind:'fizz'})});
 T('SAVE THESE',520,300,64,'#fff',{st:INK,lw:14});
 at(520,420,pop(t,a+.2,.3),-.012,()=>{glow('#000',26);rr(-420,-58,840,116,30,'#fffdf6',0);noglow();T("Un'acqua, per favore.",0,-16,52,INK);T('A water, please.',0,32,30,'#C21F55',{w:700})});
 at(520,565,pop(t,a+.4,.3),.012,()=>{glow('#000',26);rr(-420,-58,840,116,30,'#fffdf6',0);noglow();T('Naturale o frizzante?',0,-16,52,INK);T('Still or sparkling?',0,32,30,'#C21F55',{w:700})});
 at(520,710,pop(t,a+.6,.3),-.012,()=>{glow('#000',26);rr(-420,-58,840,116,30,'#fffdf6',0);noglow();T('Frizzante, grazie.',0,-16,52,INK);T('Sparkling, thanks.',0,32,30,'#C21F55',{w:700})});
 at(520,1250,pop(t,a+.8,.3)*(1+.02*wob(t,8)),0,()=>{glow('#000',26);rr(-420,-58,840,116,58,INK,0);noglow();T('FOLLOW @italianbeforeitaly',0,3,48,'#fff')});
 c.globalAlpha=seg(t,a+1,a+1.4);T('Italian: Pietro, a native speaker. English: AI voice.',520,1455,27,'#fff',{w:700,st:INK,lw:8});c.globalAlpha=1}
function cover(){const t=1.0;NOW=0;cam(540,960,1,()=>{bg('#0a9a52','#2fd07a','#b8f7c8');for(let i=0;i<5;i++)beam(540,900,PI+(-1.1+i*.5),170,1400,'rgba(255,255,255,.3)');halo(560,1000,560,'rgba(255,255,255,.8)');floor3('#ff5a3d',{tile:'#ff4a2a',size:3.4,r:.4});
  fox(t,{x:560,y:1590,s:1.12,z:-60,nolegs:true,lh:[-200,-560],rh:[200,-590],f:{ang:true,lx:-.15,ly:.1}});bottle3(230,1450,1.7,{z:120,kind:'nat',r:.1});bottle3(870,1450,1.7,{z:120,kind:'fizz',r:-.1})},{pitch:.15,still:true});
 cam(540,960,1,()=>{text3('Still or',540,500,130,'#ffffff',{z:220});text3('sparkling?',540,640,130,'#ffd21f',{z:220})},{still:true,pitch:-.05,floor:false})}
function episode(){return{shots:[[0,s1],[e('n2')-.1,s2,'tail'],[e('n3')-.18,s3,'l'],[e('n4')-.12,s4,'zoom'],[e('n5')-.15,s5,'u'],[e('n6')-.12,s6,'iris'],[e('n7')-.14,s7,'tail'],[e('n8')-.2,s8,'l'],[e('n9')-.35,s9,'cut'],[e('c2')-.14,s10,'l'],[e('c4')-.14,s11,'u'],[e('c3')-.14,s12,'zoom'],[e('n10')-.2,s13,'iris']],
 caps:{n2:"I won't *touch your *pizza.",n3:'I just wait for the *water *question.',n4:'You order water. *Nailed *it.',n5:'A *this or *that question. And you say, *yes!',n6:'The kind waiter has to *guess. *Sparkling.',n7:'You wanted *still. Now you *sneeze bubbles, and your crust? *Mine.',n8:'It was never a *yes or *no question. It was a *choice.',n9:'Want to *beat me? Order it *yourself.',n10:'Follow *Italian *Before *Italy,',n11:'for the lines I hope you *never *learn.'},
 capOpt:{n10:{y:1375,n:4},n11:{y:1375,n:4}},
 meter:{label:'BUBBLES UP YOUR NOSE',from:e('n4')-.1,to:e('n10')-.2,v0:0,steps:[[e('n6')+1.6,.4,.4],[e('n7')+1.0,1,.6],[z('c3')+.2,0,.5]],read:v=>String(Math.round(v*100))+'%'},
 handleUntil:e('n10')-.2,cover}}
