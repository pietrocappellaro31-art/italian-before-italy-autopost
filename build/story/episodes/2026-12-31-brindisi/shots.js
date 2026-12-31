/* Episode 2026-12-31-brindisi: the Fox lets one word ("brindisi") pass you by at midnight. Clips: toast group (W06-047, 048, 050). */
const gl=(b,s=.55,f=1)=>flute(b[0]+4,b[1]+70,s,f);
function zip(x,y,s){at(x,y,s,0,()=>{rr(-34,-8,68,16,8,'#C9D2E8',4,INK);for(let i=0;i<6;i++){c.beginPath();c.moveTo(-26+i*10,-8);c.lineTo(-26+i*10,8);sh(null,3,INK)}rr(26,-4,18,26,5,YL,4,INK)})}
function s1(t){const L=z('n1'),q=eo(seg(t,L-.35,L+.1));cam(lerp(540,560,seg(t,0,L)),lerp(960,930,seg(t,0,L)),lerp(1,1.08,seg(t,0,L))+q*.1,()=>{bg('#120E7A','#4B1BC4','#C02A9E','#FF6E7A');stars(t,40,1);
  burst(t,170,700,0,'#5CF2FF',150,1.4);burst(t,930,640,.5,'#FFD21F',170,1.6);
  clockFace(735,930,300,23*60+59-0*seg(t,0,L),{});roofs(t,1390,'#2A1270','#3D1A94','#FFD98A',-t*14);floor(1385,'#7A1FB0','#3E0F80');
  // the fox rises behind the clock with your glass
  const r=22*Math.abs(wob(t,5));fox(t,{x:760,y:1560-r,s:1.22,nolegs:true,noshadow:true,lh:[-200,-560],rh:[190,-640-wob(t,8)*20],f:{open:t>L-.55?.8:0,ang:true,lx:-.8,ly:.3,happy:t>L-.4},hold:(a,b)=>gl(b,.6)});
  you(t,{x:235,y:1500,s:.98,tilt:0,lh:[-120,-560],rh:[130,-400],f:{wide:true,lx:.9,ly:-.3,m:'flat',sweat:true}});zip(235,1500-.98*594,.98);});
 at(262,668,1,-.05,()=>{glow('#fff',22);rr(-190,-66,380,132,22,INK,6,'#fff');noglow();T('YOUR TOAST',0,-32,34,'#fff');for(let i=0;i<3;i++)ci(-50+i*50,24,13,Math.sin(t*6-i)>0?YL:'rgba(255,255,255,.3)',0)});
 const w=timed('If I wanted you *silent at *midnight in Italy,',e('n1'),L-.25);const rows=[[0,1,2,3],[4,5],[6,7,8]],sz=[70,124,88];rows.forEach((r,i)=>{const S=sz[i];c.font=`900 ${S}px Mont`;const sp=S*.27;let W0=-sp;const m=r.map(k=>{const q=c.measureText(w[k].s.replace(',','')).width,x=W0+sp;W0+=q+sp;return[k,x]});const sc=Math.min(1,890/W0);at(520,[290,392,500][i],sc,0,()=>m.forEach(([k,x])=>{const on=seg(t,w[k].t-.05,w[k].t+.06);T(w[k].s.replace(',',''),-W0/2+x,0,S,w[k].hl&&on>.5?YL:'#fff',{a:'left',st:INK,lw:24})}))})}
function s2(t){const a=e('n2'),X=z('n2')-.12;cam(lerp(600,560,seg(t,a-.2,X)),850,1.08+.1*eo(seg(t,X,X+.12)),()=>{rooftop(t,-t*30);
  you(t,{x:400,y:1385,s:1.12,rh:[120,-470],lh:[-110,-320],f:t>X?{wide:true,lx:1,m:'o'}:{lx:-.7,ly:-1,m:'smile'},hold:(p,b)=>{if(t<a+.7)gl(b,.5)}});
  const k=io(seg(t,a,a+.7));fox(t,{x:lerp(860,760,k),y:1385,s:1.12,lean:.1,eL:1,lh:[lerp(-90,-260,k),lerp(-300,-480,k)],rh:[120,-470],f:t>X?{lx:.6,m:'smile'}:{lx:-.9,ang:true},hold:(p)=>{if(k>.9)gl(p,.5)}});});
 cross(560,1150,115,t,X);tag('TOO OBVIOUS',540,470,t,X+.06,{bg:FX,col:'#fff',size:84,r:-.05})}
function s3(t){const a=e('n3'),b=e('c1'),k=io(seg(t,b-.5,b+.05));cam(lerp(330,820,k),lerp(880,830,k),1.1+.04*seg(t,a-.2,a+1),()=>{rooftop(t,-20);
  // the fox hides behind an ice bucket on the parapet
  const lo=io(seg(t,a+.4,a+.8));fox(t,{x:250,y:1330-lo*40,s:1.05,nolegs:true,noshadow:true,lh:[-120,-470],rh:[120,-470],f:{ang:true,lx:.9,m:'smile'}});
  at(250,1330,1,wob(t,3)*.02,()=>{rr(-150,-300,300,300,[20,20,60,60],'#C9D2E8',7,INK);c.fillStyle='#E8EEFF';c.fillRect(-140,-290,40,280);rr(-170,-320,340,40,16,'#E8EEFF',6,INK);for(const q of[-50,40])at(q,-310,1,q>0?.25:-.2,()=>{rr(-26,-210,52,200,16,'#1E8A4A',5,INK);rr(-12,-250,24,50,6,'#1E8A4A',5,INK);rr(-26,-130,52,60,6,YL,0)})});
  you(t,{x:560,y:1400,s:1.1,rh:[110,-470],lh:[-96,-300],f:t>z('c1')-.4?{wide:true,lx:.9,m:'wob'}:{lx:.9,m:'smile'},hold:(p,q)=>gl(q,.5)});
  host(t,{x:900,y:1400,s:1.12,lh:[-96,-300],rh:[120,-660+wob(t,6)*10],f:{open:mouth('c1',t),lx:-.8,m:'smile'},hold:(p,q)=>gl(q,.55)});});
 bubble(t,{it:'Facciamo un *brindisi!',en:'???',ea:z('c1')-.5,es:52,ec:FX,a:b,b:z('c1')-.3,out:e('n4')-.12,x:560,y:470,tx:760,ty:720,size:88,maxw:720})}
function s4(t){const a=e('n4')-.12,k=seg(t,a,a+1.4);cam(540,960,1+.08*k,()=>{bg('#0059FF','#1FA2FF','#7FE3FF');rays(700,760,1700,18,t*.3,'rgba(255,255,255,.12)');
  const pin=italyMap(600,820,46,{r:-.03})([17.95,40.65]);const p=pop(t,a+.35,.35);at(pin[0],pin[1]-(1-p)*300,1,0,()=>{c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-60,-70,-46,-130,0,-130);c.bezierCurveTo(46,-130,60,-70,0,0);sh(FX,6,'#fff');ci(0,-86,18,'#fff',0)});
  tag('BRINDISI',pin[0]-60,pin[1]-200,t,a+.55,{bg:YL,size:52,r:.05});
  you(t,{x:300,y:2300,s:2.05,nolegs:true,noshadow:true,lh:[-120,-560],rh:[140,-640],tilt:wob(t,3)*.05,f:{wide:true,m:'o',lx:.8,ly:-.6},hold:(p,q)=>phone(q[0],q[1]-30,1,.2)})})}
function s5(t){const a=e('n5'),k=eo(seg(t,a-.1,a+.5));cam(540,900,1.02+.05*seg(t,a,z('n5')),()=>{bg('#FF6A00','#FF9A1F','#FFD45C');rays(540,700,1800,20,-t*.25,'rgba(255,255,255,.14)');floor(1450,'#E0540A','#B23A06');
  departures(540,440,[['MILANO','23:40','BIN 2'],['BRINDISI','23:59','BIN 4'],['ROMA','00:15','BIN 6']],t,1);
  suitcase(lerp(-200,230,k),1560,1,'#2F6BFF');you(t,{x:lerp(-100,400,k),y:1560,s:.86,walk:t<a+.5?t*10:undefined,rh:[90,-470],lh:[-120,-330],f:{lx:.6,ly:-1,m:'smile'},hold:(p,q)=>phone(q[0],q[1]-30,.9,.15)});
  fox(t,{x:800,y:1560,s:.86,flip:true,rh:[150,-650+wob(t,12)*40],lh:[-96,-320],f:{happy:true,m:'smile'},hold:(p,q)=>{at(q[0],q[1],1,wob(t,12)*.4,()=>po([[0,0],[90,-20],[70,60]],'#fff',4,INK))}})})}
function s6(t){const a=e('n6'),n=[.2,.45,.7,.95].filter(q=>t>a+q).length;cam(560,860,1.06+.05*seg(t,a,z('n6')),()=>{rooftop(t,-60);
  for(let i=0;i<4;i++){const up=t>a+.2+i*.25;ext(t,i,{x:520+i*150,y:1330-(i%2)*20,s:.85,rh:[90,up?-640:-330],lh:[-96,-320],f:{happy:up}},['#18C08F','#FF4F9A','#2F6BFF','#FF8A1F'][i],'#FFF3D6')}
  for(let i=0;i<4;i++){const up=t>a+.2+i*.25;if(up){const x=520+i*150+90*.85,y=1330-(i%2)*20-640*.85;flute(x+4,y+60,.42)}}
  if(t>a+1.05){const s=pop(t,a+1.05);for(let i=0;i<8;i++){const g=i*.785;at(820+Math.cos(g)*90*s,720+Math.sin(g)*90*s,s,g,()=>po([[0,-22],[6,-6],[22,0],[6,6],[0,22],[-6,6],[-22,0],[-6,-6]],YL,0))}}
  suitcase(130,1390,1,'#2F6BFF');you(t,{x:260,y:1390,s:1.1,rh:[90,-470],lh:[-110,-300],f:{wide:t>z('n6')-1,lx:.8,m:t>z('n6')-1?'o':'smile',sweat:t>z('n6')-1},hold:(p,q)=>phone(q[0],q[1]-30,.9,.15)})});
 stat('GLASSES UP',String(n),780,420,t,a+.1,{bump:a+[.2,.45,.7,.95][Math.max(0,n-1)]});if(t>z('n6')-.9)tag('EXCEPT YOURS',330,540,t,z('n6')-.9,{bg:FX,col:'#fff',size:56,r:-.06})}
function s7(t){const a=e('n7')-.12;for(const[i,col,col2,l,sub]of[[0,'#0059FF','#3FC3FF','BRINDISI','a city'],[1,'#FF2F7E','#FFB04A','un brindisi','a toast']]){c.save();c.beginPath();if(!i){c.moveTo(0,0);c.lineTo(600,0);c.lineTo(480,H);c.lineTo(0,H)}else{c.moveTo(600,0);c.lineTo(W,0);c.lineTo(W,H);c.lineTo(480,H)}c.clip();c.fillStyle=grad(0,H,col,col2);c.fillRect(0,0,W,H);const x=i?808:272;rays(x,1010,1300,14,t*(i?-.25:.25),'rgba(255,255,255,.13)');halo(x,980,360,'rgba(255,255,255,.45)');const p=pop(t,a+(i?1.3:.2),.35);
  if(!i)at(x,1000+(1-p)*-500,1,0,()=>{italyMap(-10,0,26);const q=[(17.95-12.2)*26-10,(42-40.65)*26*1.3];at(q[0],q[1],1,0,()=>{c.beginPath();c.moveTo(0,0);c.bezierCurveTo(-40,-46,-30,-86,0,-86);c.bezierCurveTo(30,-86,40,-46,0,0);sh(FX,5,'#fff');ci(0,-56,12,'#fff',0)})});
  else at(x,1150+(1-p)*-500,1,0,()=>{const cl=t>a+1.7?1:0;flute(-60+cl*22,0,.75,.85);at(0,0,1,0,()=>{});flute(60-cl*22,0,.75,.85);if(cl){const s=pop(t,a+1.7);for(let j=0;j<6;j++){const g=j*1.047;at(Math.cos(g)*70*s,-230+Math.sin(g)*70*s,s*.8,g,()=>po([[0,-18],[5,-5],[18,0],[5,5],[0,18],[-5,5],[-18,0],[-5,-5]],'#fff',0))}}});
  c.restore();tag(l,x,560,t,a+.1+(i?1.2:0),{size:i?58:62,bg:'#fff',col:i?'#E8186A':'#0050D8'});c.globalAlpha=seg(t,a+(i?1.35:.3),a+(i?1.5:.45));T(sub,x,650,46,'#fff',{w:900,st:INK,lw:12});c.globalAlpha=1}
 c.beginPath();c.moveTo(600,0);c.lineTo(480,H);glow('#fff',30);sh(null,12,'#fff');noglow();at(541,945,pop(t,a+1.9,.25),0,()=>{glow('#fff',26);ci(0,0,74,YL,8,'#fff');noglow();T('=',0,0,110,INK)})}
function s8(t){const a=e('n8'),k=io(seg(t,a+.5,a+.9));cam(lerp(560,500,k),lerp(860,800,k),1.04+.1*k,()=>{bg('#007A6E','#12B8A0','#9BF0C8');for(let i=0;i<7;i++)beam(730,560,-1.3+i*.43+wob(t,.7,i)*.05,160,1300,'rgba(255,240,150,.30)');floor(1330,'#0A8A7A','#05605A');
  fox(t,{x:700,y:1380,s:1.24,halo:true,lh:[-60,-400],rh:[60,-400],af:true,f:{happy:t<a+.8,lx:-.8,m:'smile'},tilt:-.05});
  at(290,880,1,-.04,()=>{glow('#fff',20);rr(-150,-150,300,300,30,'#fff',0);noglow();zip(0,0,3.2)})});
 stat('WORDS I SAID','0',270,400,t,a+.3,{bump:a+.3})}
function s9(t){const a=e('n9'),X=a+1.1;cam(560,790,1.06+.08*seg(t,X,z('n9')),()=>{rooftop(t,-90);
  fox(t,{x:780,y:1420,s:1.26,af:true,lh:[70,-430],rh:[-70,-400],eL:-1,eR:1,f:{ang:true,lx:-.6,m:'smile'},tilt:.05});
  const k=eo(seg(t,X,X+.4));if(k<1)suitcase(lerp(240,-200,k),1400,1.05,'#2F6BFF');you(t,{x:330,y:1400,s:1.1,lh:[-96,-300],rh:[lerp(96,150,k),lerp(-300,-660,k)],f:{brow:1,lx:.8,m:'smirk'},hold:(p,q)=>{if(k>0)gl(q,.5)}})});
 tag('HOW TO BEAT ME',540,455,t,a+.25,{bg:YL,size:80,r:-.03})}
function s10(t){const a=e('c2'),L=z('c2'),d=t>L-.4;cam(560,800,1.08+.05*seg(t,a,L+.4),()=>{rooftop(t,-120);
  fox(t,{x:180,y:1420,s:.98,rot:d?wob(t,40)*.012:0,lh:d?[-60,-640]:[-96,-320],rh:d?[60,-640]:[96,-320],f:d?{wide:true,open:.9,lx:.6,sweat:true}:{ang:true,lx:.9}});
  const k=eo(seg(t,a+.15,a+.5));you(t,{x:480,y:1410,s:1.14,hat:true,rh:[lerp(130,190,k),-560],lh:[-96,-300],f:{open:mouth('c2',t),m:'smirk',lx:.8,brow:.7},hold:(p,q)=>gl(q,.5)});
  host(t,{x:880,y:1410,s:1.12,lh:[lerp(-130,-190,k),-560],rh:[96,-300],f:{happy:t>L-.3,lx:-.8,m:'smile'},hold:(p)=>gl(p,.5)});
  if(k>.95){const s=pop(t,a+.5);for(let j=0;j<8;j++){const g=j*.785;at(680+Math.cos(g)*80*s,700+Math.sin(g)*80*s,s,g,()=>po([[0,-20],[6,-6],[20,0],[6,6],[0,20],[-6,6],[-20,0],[-6,-6]],YL,0))}}});
 bubble(t,{it:'*Cin *cin!',en:'Cheers!',a,b:L-.2,out:e('n10')-.2,x:520,y:470,tx:470,ty:700,size:112,es:52,maxw:900,gl:YL});
 if(t>L-.1)for(let i=0;i<26;i++){const u=t-L+.1,g=i*.2417*6.283;at(620+Math.cos(g)*u*1100,800+Math.sin(g)*u*900+u*u*500,1,u*9+i,()=>{c.fillStyle=[YL,FX,'#fff','#2FE0A0'][i%4];c.fillRect(-14,-8,28,16)})}}
function s11(t){const a=e('n10'),k=io(seg(t,a+.8,z('n10')-.1));cam(540,880,1.02+.08*seg(t,a,z('n10')),()=>{bg('#0B0F5E','#2A2AB8','#6A5CFF');stars(t,50,9);rays(540,820,1800,20,t*.3,'rgba(255,255,255,.08)');
  clockFace(540,800,330,23*60+59+k,{gl:'#7FE9FF'});floor(1380,'#2626A0','#14146A');
  fox(t,{x:860,y:1440,s:1.04,flip:true,lh:[-150,-600],rh:[120,-620],f:{wide:true,sweat:true,lx:-.8,ly:-.6,m:'sad'}});
  you(t,{x:230,y:1440,s:1.04,lh:[-96,-300],rh:[150,-660],f:{brow:1,lx:.6,ly:-.6,m:'smirk'},hold:(p,q)=>gl(q,.5)})});
 if(t>z('n10')-.2)tag('00:00',540,800,t,z('n10')-.2,{bg:FX,col:'#fff',size:110,r:-.04})}
function s12(t){const a=e('c3'),L=z('c3'),y=eo(seg(t,L-.1,L+.6));cam(540,820,1.03+.06*seg(t,a,L),()=>{bg('#3A0CA3','#B5179E','#FF6D3F');for(let i=0;i<6;i++)burst(t,150+i*160,300+(i%3)*140,i*.27,['#FFD21F','#5CF2FF','#FF7AD9','#7CFF6B'][i%4],170,1.3);floor(1380,'#8E1690','#5A0E6A');
  fox(t,{x:860,y:1420-y*1400,s:1.0,rot:y*1.5,lh:[-150,-620],rh:[120,-640],f:{wide:true,open:.8,m:'sad',sweat:true,lx:-.7}});
  you(t,{x:375,y:1420,s:1.24,shades:t>L,lh:[-100,-420],rh:[180,-660],f:{open:mouth('c3',t),brow:.6,lx:.4,m:'smirk'},hold:(p,q)=>gl(q,.5)})});
 bubble(t,{it:'Al *nuovo *anno!',en:'To the new year!',a,b:L-.3,out:L+.65,x:530,y:480,tx:440,ty:690,size:104,es:48,maxw:820,gl:YL,col:'#C21F8A'})}
function s13(t){const a=e('n11')-.2;cam(540,960,1+.03*seg(t,a,TL.T),()=>{bg('#3A1AC9','#C02A9E','#FF8A3D');rays(540,1130,1900,22,t*.18,'rgba(255,255,255,.14)');halo(540,1150,560,'rgba(255,250,200,.6)');burst(t,170,1000,0,'#FFD21F',150,1.5);burst(t,910,1050,.7,'#5CF2FF',150,1.5);floor(1440,'#B01F8A','#6A1070');
  fox(t,{x:540,y:1720,s:1.3,af:true,lh:[-176,-560+wob(t,10)*12],rh:[176,-560-wob(t,10)*12],f:t<e('n12')+.7?{ang:true,lx:wob(t,2)*.6,m:'smile'}:{m:'sad',lx:wob(t,3),sweat:true}});
  [['Facciamo un brindisi!',"Let's make a toast!"],['Cin cin!','Cheers!'],['Al nuovo anno!','To the new year!']].forEach((q,i)=>{at(520,415+i*138,pop(t,a+.25+i*.22,.3),[-.012,.012,-.008][i],()=>{glow('#fff',24);rr(-410,-60,820,120,28,'#fff',0);noglow();T(q[0],0,-18,54,INK);T(q[1],0,33,32,'#C21F55',{w:700})})});
  });T('SAVE THESE THREE',520,300,62,'#fff',{st:INK,lw:18});
 at(520,1250,pop(t,a+.45,.3)*(1+.02*wob(t,8)),0,()=>{glow('#fff',34);rr(-420,-58,840,116,58,INK,7,'#fff');noglow();T('FOLLOW @italianbeforeitaly',0,3,48,'#fff')});
 c.globalAlpha=seg(t,a+1,a+1.4);T('Italian: Pietro, a native speaker. English: AI voice.',520,1455,27,'#fff',{w:700,st:INK,lw:8});c.globalAlpha=1}
function cover(){const t=1.05;bg('#120E7A','#4B1BC4','#C02A9E','#FF6E7A');stars(t,40,1);burst(t,200,1180,.2,'#5CF2FF',150,9);burst(t,890,820,.4,'#FFD21F',170,9);
 roofs(t,1430,'#2A1270','#3D1A94','#FFD98A',-40);clockFace(240,900,150,23*60+59);floor(1425,'#7A1FB0','#3E0F80');rr(-100,1340,1300,30,10,'#F2D9FF',0);for(let i=0;i<14;i++)rr(-60+i*90,1370,34,90,14,'#E6C6FF',0);
 fox(t,{x:600,y:1830,s:1.5,nolegs:true,noshadow:true,lh:[-210,-600],rh:[190,-560],f:{ang:true,lx:-.3,ly:.2,m:'smile'},hold:(a,b)=>flute(b[0]+4,b[1]+70,.62)});
 T('Brindisi?',540,520,140,'#fff',{st:INK,lw:30});T('toast or city?',540,660,92,YL,{st:INK,lw:26})}
function episode(){return{shots:[[0,s1],[e('n2')-.1,s2,'tail'],[e('n3')-.18,s3,'l'],[e('n4')-.12,s4,'zoom'],[e('n5')-.12,s5,'u'],[e('n6')-.15,s6,'tail'],[e('n7')-.14,s7,'l'],[e('n8')-.2,s8,'iris'],[e('n9')-.2,s9,'cut'],[e('c2')-.14,s10,'l'],[e('n10')-.2,s11,'zoom'],[e('c3')-.12,s12,'iris'],[e('n11')-.2,s13,'tail']],
 caps:{n2:"I wouldn't *steal your *glass.",n3:"I'd just let your host say *one *word.",n4:"You think it's a *city on the *map.",n5:'So you check the *trains.',n6:'Every glass goes *up. Except *yours.',n7:"Funny thing: it *is a *city, and it's also the word for a *toast.",n8:"And I didn't say a *thing.",n9:'Want to *beat me? Raise your glass and *say *this.',n10:'And when the clock hits *twelve, *this.',n11:'Follow *Italian *Before *Italy,',n12:'for the lines I hope you *never *learn.'},
 capOpt:{n11:{y:1375,n:4},n12:{y:1375,n:4}},
 meter:{label:'AWKWARD',from:e('n3')-.1,to:e('n11')-.2,v0:.1,steps:[[e('n4'),.4,.6],[e('n5')+.3,.65,.6],[e('n6')+1,1,1.2],[e('c2')+.3,.3,.4],[z('c3')-.3,.04,.4]],read:v=>Math.round(v*100)+'%'},
 blur:[[e('c1')-.48,e('c1')+.04]],handleUntil:e('n11')-.2,cover}}
