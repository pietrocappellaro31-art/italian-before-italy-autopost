/* Episode 2026-12-31-nonno-sonno: the Fox steals one N and grandpa (nonno) becomes "ninth" (nono). Clips: double_consonants_2 (W06-018, 019, 022) and resolutions (W06-028). */
function word(x,y,s,lift,t,o={}){const L=['N','O','N','N','O'];at(x,y,s,0,()=>L.forEach((ch,i)=>{if(i==3){if(!o.skip)tile(-240+i*120+lift*260,lift*140,1,ch,o.col||YL,INK,lift*.4)}else tile(-240+i*120,0,1,ch,CRM)}))}
function zzz(t,x,y){for(let i=0;i<3;i++){const k=(t*.6+i/3)%1;c.globalAlpha=Math.sin(k*Math.PI);T('z',x+k*90+i*10,y-k*160,40+k*40,'#fff',{st:INK,lw:10})}c.globalAlpha=1}
function rosette(x,y,s,p=1){at(x,y,s*p,0,()=>{po([[-40,40],[-70,160],[-20,130],[0,170],[0,50]],FX,5,INK);po([[40,40],[70,160],[20,130],[0,170],[0,50]],FX,5,INK);glow('#fff',20);ci(0,0,80,YL,7,INK);noglow();ci(0,0,58,'#FFE98A',0);T('9°',4,6,72,INK)})}
const gp=(t,o)=>nonnoFig(t,{sit:true,...o});
function s1(t){const L=z('n1'),lift=io(seg(t,0,L-.2));cam(540,lerp(960,930,seg(t,0,L)),lerp(1,1.07,seg(t,0,L))+.08*eo(seg(t,L-.3,L)),()=>{bg('#14A38B','#4CD3A0','#C8F27A');rays(540,1100,1800,18,t*.3,'rgba(255,255,255,.14)');halo(330,1100,500,'rgba(255,255,255,.4)');floor(1420,'#0E8A74','#086656');
  armchair(330,1500,1.05,'#2F6BFF');gp(t,{x:330,y:1470,s:1.02,lh:[-120,-330],rh:[110,-330],f:{happy:true,m:'smile'}});rosette(330,1060,.9,pop(t,L-.5,.35));
  word(540,650,.9,lift,t,{skip:true});fox(t,{x:850,y:1560,s:1.1,lh:[-90,-320],rh:[lerp(-180,40,lift),lerp(-700,-790,lift)],f:{ang:true,lx:-.6,ly:-.8,m:'smile',happy:t>L-.3}});tile(540+(120+lift*260)*.9,650+lift*40,.9,'N',YL,INK,lift*.4)});
 const w=timed('One letter, and I turn your *grandpa into a *number.',e('n1'),L-.25);const rows=[[0,1,2,3,4],[5,6],[7,8,9]],sz=[64,120,96];rows.forEach((r,i)=>{const S=sz[i];c.font=`900 ${S}px Mont`;const sp=S*.27;let W0=-sp;const m=r.map(k=>{const q=c.measureText(w[k].s.replace(/[,.]/g,'')).width,x=W0+sp;W0+=q+sp;return[k,x]});const sc=Math.min(1,890/W0);at(520,[300,400,512][i],sc,0,()=>m.forEach(([k,x])=>{const on=seg(t,w[k].t-.05,w[k].t+.06);T(w[k].s.replace(/[,.]/g,''),-W0/2+x,0,S,w[k].hl&&on>.5?YL:'#fff',{a:'left',st:INK,lw:24})}))})}
function s2(t){const a=e('n2'),X=z('n2')-.12;cam(lerp(600,560,seg(t,a-.2,X)),860,1.08+.1*eo(seg(t,X,X+.12)),()=>{salotto(t,-t*20);
  you(t,{x:380,y:1400,s:1.12,rh:[96,-300],lh:[-110,-300],f:t>X?{wide:true,lx:1,m:'o'}:{lx:.7,m:'smile'}});
  const k=io(seg(t,a,a+.6));fox(t,{x:790,y:1400,s:1.12,eL:1,lh:[-150,lerp(-400,-640,k)],rh:[60,lerp(-400,-660,k)],f:{ang:true,lx:-.9,m:'smile'},hold:(p,q)=>at((p[0]+q[0])/2,(p[1]+q[1])/2-60,1,-.12,()=>{rr(-120,-90,240,170,14,'#2F6BFF',7,INK);rr(-104,-74,208,138,8,'#5E8BFF',0);T('GRAMMATICA',0,-6,30,'#fff')})})});
 cross(560,1130,115,t,X);tag('TOO OBVIOUS',540,470,t,X+.06,{bg:FX,col:'#fff',size:84,r:-.05})}
function s3(t){const a=e('n3'),k=eo(seg(t,a+.2,a+1.1));cam(540,900,1.05+.08*seg(t,a,z('n3')),()=>{bg('#3A0CA3','#7209B7','#C77DFF');bokeh(t,18,'#fff',4);halo(540,820,500,'rgba(255,220,120,.35)');floor(1400,'#5A0F9E','#33086A');
  fox(t,{x:420,y:1480,s:1.25,lh:[-96,-330],rh:[150,-520],f:{ang:true,lx:.8,ly:-.5,m:'smile',happy:k>.95}});net(420+150*1.25,1480-520*1.25+30,1.2,lerp(-.1,.5,k));
  const p=[lerp(820,640,k),lerp(560,700,k)];c.globalAlpha=1;glow('#FFE14D',40);tile(p[0],p[1],.55+.1*wob(t,6),'N',YL,INK,wob(t,4)*.2);noglow();for(let i=0;i<6;i++){const g=i*1.05+t*3;ci(p[0]+Math.cos(g)*70,p[1]+Math.sin(g)*70,6,'#FFE98A',0)}});
 tag('ONE LETTER',540,450,t,a+.3,{bg:YL,size:72,r:.04})}
function s4(t){const a=e('n4'),b=e('c1'),k=io(seg(t,b-.4,b+.1));cam(lerp(480,560,k),lerp(860,820,k),1.08+.04*seg(t,a,z('c1')),()=>{salotto(t,-30);
  armchair(780,1420,1,'#2F6BFF');gp(t,{x:780,y:1390,s:.98,lh:[-110,-330],rh:[110,-330],tilt:.18,f:{happy:true,m:'o'}});zzz(t,860,740);
  you(t,{x:330,y:1420,s:1.12,lh:[-96,-300],rh:[230,-520],f:{open:mouth('c1',t),lx:.8,m:'smile'}});
  // the fox ducks behind the chair and nets the letter as you speak
  const n=seg(t,b+.2,b+.7);fox(t,{x:1010,y:1450-80*io(seg(t,a+.3,a+.9)),s:1.0,nolegs:true,noshadow:true,lh:[-180,-560],rh:[110,-330],f:{ang:true,lx:-.8,m:'smile'}});if(n>0){glow('#FFE14D',30);tile(lerp(560,960,n),lerp(640,600,n),.45,'N',YL,INK,n*3);noglow()}});
 bubble(t,{it:'nono',en:'???',ea:z('c1')-.2,es:52,ec:FX,a:b,b:z('c1')-.3,out:e('n5')-.1,x:470,y:470,tx:390,ty:700,size:120,maxw:700})}
function s5(t){const a=e('n5')-.1;for(const[i,col,col2,it,en,on]of[[0,'#0A8F8A','#38D9C0','nonno','grandpa',e('n5')],[1,'#FF2F7E','#FF9A5C','nono','ninth',e('n5')+1]]){c.save();c.beginPath();if(!i){c.moveTo(0,0);c.lineTo(600,0);c.lineTo(480,H);c.lineTo(0,H)}else{c.moveTo(600,0);c.lineTo(W,0);c.lineTo(W,H);c.lineTo(480,H)}c.clip();c.fillStyle=grad(0,H,col,col2);c.fillRect(0,0,W,H);const x=i?808:272;rays(x,1010,1300,14,t*(i?-.25:.25),'rgba(255,255,255,.13)');halo(x,1000,360,'rgba(255,255,255,.45)');const p=pop(t,on,.35);
  if(!i){at(0,(1-p)*-600,1,0,()=>{armchair(x,1250,.7,'#2F6BFF');gp(t,{x,y:1230,s:.7,lh:[-110,-330],rh:[110,-330],f:{happy:true,m:'smile'}})})}else at(x,1000,p,0,()=>rosette(0,0,1.6));
  c.restore();tag(it,x,560,t,on,{size:66,bg:'#fff',col:i?'#E8186A':'#087F78'});c.globalAlpha=seg(t,on+.1,on+.25);T(en,x,655,48,'#fff',{w:900,st:INK,lw:12});c.globalAlpha=1}
 c.beginPath();c.moveTo(600,0);c.lineTo(480,H);glow('#fff',30);sh(null,12,'#fff');noglow();tag('YOU SAID',808,440,t,e('n5')+1.1,{bg:YL,size:40,r:.05})}
function s6(t){const a=e('n6'),n=t>a+.9;cam(540,880,1.04+.06*seg(t,a,z('n6')),()=>{bg('#C2185B','#FF4F9A','#FFB0D0');rays(540,700,1800,20,t*.2,'rgba(255,255,255,.12)');floor(1380,'#A3154E','#700E36');
  podium(540,1380);for(const[x,y,i]of[[280,1160,1],[540,1060,3],[800,1220,5]])ext(t,i,{x,y,s:.72,rh:[90,-640],lh:[-90,-330],f:{happy:true}},['#2F6BFF','#18C08F','#FF8A1F','#8A5BE8','#FFD21F','#14234F'][i],'#FFF3D6');
  // grandpa, far away on the floor, with his ninth place rosette
  gp(t,{x:930,y:1640,s:.62,sit:false,lh:[-96,-300],rh:[96,-300],f:{wide:true,m:'o',sweat:true,lx:-.5}});rosette(930,1640-.62*420,.45,pop(t,a+.5,.3));
  fox(t,{x:170,y:1700,s:.9,lh:[-120,-560],rh:[120,-560],f:{happy:true,open:.6}})});
 if(n)tag('9° = NINTH',540,470,t,a+.9,{bg:YL,size:72,r:-.04});for(let i=0;i<20;i++){const u=(t-a+i*.11)%2,x=rnd(i)*1080;c.fillStyle=['#fff',YL,'#5CF2FF'][i%3];c.fillRect(x,u*700+300,18,10)}}
function s7(t){const a=e('n7'),R=a+2.3,hold=io(seg(t,a+.4,a+1.6)),rush=seg(t,R,R+.5);cam(540,900,1.02+.05*seg(t,a,z('n7')),()=>{bg('#0B1F5E','#173AA8','#3A7BFF');stars(t,30,6);halo(540,820,560,'rgba(120,200,255,.35)');floor(1420,'#122C80','#0A1A50');
  // N O N N O with the double N stretched, then rushed
  const gap=hold*170*(1-rush);at(540,660,.88,0,()=>{tile(-330-gap/2,0,1,'N');tile(-200-gap/2,0,1,'O');if(gap>2){glow('#FFE14D',30);rr(-80-gap/2,-26,140+gap,52,26,YL,6,INK);noglow()}tile(-80-gap/2,0,1,'N',YL);if(rush<.6)tile(60+gap/2-rush*200,-rush*400,1,'N',YL,INK,rush*4);tile(190+gap/2-rush*130,0,1,'O')});
  if(hold>.1&&rush<.1){c.globalAlpha=hold;T('nonno',540,830,60,'#fff',{st:INK,lw:14});c.globalAlpha=1}if(rush>.5){T('nono',540,830,60,FX,{st:'#fff',lw:12})}
  jar(820,1440,1.05,3+(rush>.6?1:0),t);fox(t,{x:300,y:1500,s:.95,lh:[-120,-560],rh:[120,-330],f:{ang:true,lx:.6,m:'smile',happy:rush>.6}})});
 if(t<R)tag('HOLD IT LONGER',540,470,t,a+.6,{bg:'#fff',col:'#173AA8',size:66,r:-.03});else tag('RUSH IT',540,470,t,R,{bg:FX,col:'#fff',size:76,r:.04})}
function s8(t){const a=e('n8'),X=a+1.2;cam(560,800,1.06+.08*seg(t,X,z('n8')),()=>{salotto(t,-60);
  fox(t,{x:780,y:1420,s:1.24,af:true,lh:[70,-430],rh:[-70,-400],eL:-1,eR:1,f:{ang:true,lx:-.6,m:'smile'},tilt:.05});you(t,{x:330,y:1400,s:1.1,hat:false,lh:[-96,-300],rh:[150,-640],f:{brow:1,lx:.8,m:'smirk'}})});
 tag('HOW TO BEAT ME',540,455,t,a+.3,{bg:YL,size:80,r:-.03})}
function s9(t){const a=e('c2'),L=z('c2'),back=io(seg(t,L-.3,L+.25));cam(540,830,1.04+.05*seg(t,a,L+.4),()=>{bg('#0096C7','#48CAE4','#ADE8F4');rays(540,1000,1800,18,t*.25,'rgba(255,255,255,.15)');floor(1400,'#0077B6','#03507E');
  armchair(820,1440,.95,'#2F6BFF');gp(t,{x:820,y:1410,s:.92,lh:[-110,-330],rh:[110,-330],f:back>.5?{happy:true,m:'smile'}:{wide:true,m:'o',lx:-.5}});
  you(t,{x:300,y:1440,s:1.12,hat:false,lh:[-96,-300],rh:[180,-560],f:{open:mouth('c2',t),m:'smirk',lx:.8,brow:.6}});
  // the stolen N flies out of the jar, back home
  jar(560,1720,.7,back>.5?2:3,t);if(back>0&&back<1){glow('#FFE14D',30);tile(lerp(560,820,back),lerp(1560,760,back),.5,'N',YL,INK,back*6);noglow()}if(back>=1)rosette(820,1060,.6*(1-seg(t,L+.25,L+.5)),1)});
 bubble(t,{it:'*nonno',en:'grandpa',a,b:L-.3,out:e('n9')-.15,x:430,y:470,tx:330,ty:690,size:120,es:50,maxw:700,gl:YL})}
function s10(t){const a=e('n9'),y=io(seg(t,a+.3,a+1.2));cam(lerp(600,700,y),lerp(880,830,y),1.1+.12*y,()=>{salotto(t,-90);
  armchair(780,1420,1,'#2F6BFF');gp(t,{x:780,y:1390,s:.98,lh:[-130,-650*y-330*(1-y)],rh:[130,-650*y-330*(1-y)],f:{open:y>.5?.9:0,happy:true,m:'o'}});if(y>.6)zzz(t,880,720);
  you(t,{x:330,y:1420,s:1.12,hat:false,lh:[-96,-300],rh:[200,-520],f:{lx:.8,m:'smile'}})});
 stat('YAWNS','1',830,420,t,a+.9,{bump:a+.9})}
function s11(t){const a=e('c3'),L=z('c3'),d=t>L-.5;cam(560,820,1.06+.05*seg(t,a,L+.3),()=>{salotto(t,-120);
  armchair(860,1440,.92,'#2F6BFF');gp(t,{x:860,y:1410,s:.9,lh:[-110,-330],rh:[110,-330],tilt:.2,f:{happy:true,m:'o'}});zzz(t,940,780);
  you(t,{x:520,y:1440,s:1.12,hat:false,lh:[-96,-300],rh:[200,-560],f:{open:mouth('c3',t),m:'smirk',lx:.8,brow:.7}});
  fox(t,{x:170,y:1440,s:.98,rot:d?wob(t,40)*.012:0,lh:d?[-60,-640]:[-96,-320],rh:d?[60,-640]:[96,-320],f:d?{wide:true,open:.9,lx:.6,sweat:true}:{ang:true,lx:.9}})});
 bubble(t,{it:'Il *nonno ha *sonno.',en:'Grandpa is sleepy.',a,b:L-.3,out:e('n10')-.15,x:540,y:470,tx:540,ty:700,size:100,es:48,maxw:900,gl:YL});
 if(t>L-.1)for(let i=0;i<26;i++){const u=t-L+.1,g=i*.2417*6.283;at(560+Math.cos(g)*u*1100,820+Math.sin(g)*u*900+u*u*500,1,u*9+i,()=>{c.fillStyle=[YL,FX,'#fff','#2EC4B6'][i%4];c.fillRect(-14,-8,28,16)})}}
function s12(t){const a=e('n10'),k=eo(seg(t,a+.2,a+.9));cam(540,900,1.03+.06*seg(t,a,z('n10')),()=>{bg('#F77F00','#FCBF49','#FFE8A3');rays(540,760,1800,20,t*.2,'rgba(255,255,255,.16)');floor(1400,'#E36414','#9A3412');
  // a tear-off calendar: 31 DICEMBRE flies away, 1 GENNAIO underneath
  at(540,760,1,0,()=>{glow('#fff',24);rr(-230,-250,460,500,30,'#fff',8,INK);noglow();rr(-230,-250,460,120,[30,30,0,0],FX,8,INK);T('GENNAIO',0,-190,56,'#fff');T('1',0,60,240,INK)});
  if(k<1)at(540+k*700,760-k*500,1,k*1.2,()=>{rr(-230,-250,460,500,30,'#fff',8,INK);rr(-230,-250,460,120,[30,30,0,0],'#2F6BFF',8,INK);T('DICEMBRE',0,-190,52,'#fff');T('31',0,60,220,INK)});
  you(t,{x:220,y:1460,s:1.0,hat:false,lh:[-96,-300],rh:[150,-640],f:{happy:true,m:'smile'}});fox(t,{x:870,y:1460,s:1.0,flip:true,lh:[-150,-600],rh:[120,-620],f:{wide:true,sweat:true,lx:-.8,m:'sad'}})})}
function s13(t){const a=e('c4'),L=z('c4'),y=eo(seg(t,L-.1,L+.6));cam(540,820,1.03+.06*seg(t,a,L),()=>{bg('#240046','#5A189A','#E0AAFF');for(let i=0;i<6;i++)burst(t,150+i*160,320+(i%3)*130,i*.27,['#FFD21F','#5CF2FF','#FF7AD9','#7CFF6B'][i%4],160,1.3);floor(1400,'#3C096C','#240046');
  fox(t,{x:860+y*900,y:1420,s:1.0,rot:y*.6,lh:[-150,-620],rh:[120,-640],f:{wide:true,open:.8,m:'sad',sweat:true,lx:-.7}});
  you(t,{x:375,y:1420,s:1.24,hat:false,shades:t>L,lh:[-100,-420],rh:[180,-660],f:{open:mouth('c4',t),brow:.6,lx:.4,m:'smirk'}})});
 bubble(t,{it:"Quest'*anno imparo l'italiano!",en:"This year I'm learning Italian!",a,b:L-.3,out:L+.65,x:540,y:480,tx:440,ty:690,size:86,es:44,maxw:820,gl:YL,col:'#7B2CBF'})}
function s14(t){const a=e('n11')-.2;cam(540,960,1+.03*seg(t,a,TL.T),()=>{bg('#0FA3B1','#2EC4B6','#B9F18C');rays(540,1130,1900,22,t*.18,'rgba(255,255,255,.16)');halo(540,1150,560,'rgba(255,250,200,.6)');floor(1440,'#0E8A74','#086656');
  fox(t,{x:540,y:1720,s:1.3,af:true,lh:[-176,-560+wob(t,10)*12],rh:[176,-560-wob(t,10)*12],f:t<e('n12')+.7?{ang:true,lx:wob(t,2)*.6,m:'smile'}:{m:'sad',lx:wob(t,3),sweat:true}});
  [['nonno / nono','grandpa / ninth'],['Il nonno ha sonno.','Grandpa is sleepy.'],["Quest'anno imparo l'italiano!","This year I'm learning Italian!"]].forEach((q,i)=>{at(520,415+i*138,pop(t,a+.25+i*.22,.3),[-.012,.012,-.008][i],()=>{glow('#fff',24);rr(-430,-60,860,120,28,'#fff',0);noglow();T(q[0],0,-18,i==2?44:54,INK);T(q[1],0,33,32,'#C21F55',{w:700})})});
  });T('SAVE THESE THREE',520,300,62,'#fff',{st:INK,lw:18});
 at(520,1250,pop(t,a+.45,.3)*(1+.02*wob(t,8)),0,()=>{glow('#fff',34);rr(-420,-58,840,116,58,INK,7,'#fff');noglow();T('FOLLOW @italianbeforeitaly',0,3,48,'#fff')});
 c.globalAlpha=seg(t,a+1,a+1.4);T('Italian: Pietro, a native speaker. English: AI voice.',520,1455,27,'#fff',{w:700,st:INK,lw:8});c.globalAlpha=1}
function cover(){const t=1.05;bg('#14A38B','#4CD3A0','#C8F27A');rays(540,1100,1800,18,.3,'rgba(255,255,255,.14)');floor(1440,'#0E8A74','#086656');
 armchair(320,1500,1.0,'#2F6BFF');gp(t,{x:320,y:1470,s:.98,lh:[-120,-330],rh:[110,-330],f:{happy:true,m:'smile'}});rosette(320,1070,.8);
 fox(t,{x:800,y:1600,s:1.1,lh:[-90,-320],rh:[60,-760],f:{ang:true,lx:-.6,ly:-.6,m:'smile'}});tile(870,800,.85,'N',YL,INK,.3);
 T('Nonno',540,500,140,'#fff',{st:INK,lw:30});T('or nono?',540,650,120,YL,{st:INK,lw:28})}
function episode(){return{shots:[[0,s1],[e('n2')-.1,s2,'tail'],[e('n3')-.18,s3,'zoom'],[e('n4')-.12,s4,'l'],[e('n5')-.1,s5,'u'],[e('n6')-.2,s6,'tail'],[e('n7')-.15,s7,'iris'],[e('n8')-.2,s8,'l'],[e('c2')-.14,s9,'zoom'],[e('n9')-.2,s10,'l'],[e('c3')-.12,s11,'cut'],[e('n10')-.2,s12,'tail'],[e('c4')-.12,s13,'iris'],[e('n11')-.2,s14,'tail']],
 caps:{n2:"I wouldn't touch your *grammar.",n3:"I'd just steal one *tiny *letter.",n4:'You want to say *grandpa. *Listen.',n5:"That's not grandpa. That means *ninth.",n6:'Well done. Your grandpa just came *ninth.',n7:'A *double letter is held a little *longer. Rush it, and the word *changes.',n8:'Want to *beat me? *Hold the double letter.',n9:"Then tell everyone he's *sleepy.",n10:'And make this your *promise for the year.',n11:'Follow *Italian *Before *Italy,',n12:'for the lines I hope you *never *learn.'},
 capOpt:{n11:{y:1375,n:4},n12:{y:1375,n:4}},
 meter:{label:'LETTERS STOLEN',from:e('n3')-.1,to:e('n11')-.2,v0:0,steps:[[e('c1')+.3,1,.4],[z('c2')-.3,0,.4]],read:v=>v>.5?'1':'0'},
 blur:[[e('c1')-.4,e('c1')+.1]],handleUntil:e('n11')-.2,cover}}
