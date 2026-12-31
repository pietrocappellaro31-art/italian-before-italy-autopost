/* Real 3D for the Fox stories (house look, owner 31 Dec 2026). Loaded after kit.js, which keeps timing, captions, bubbles and easing.
   Same coordinates as the flat kit: x and y in pixels of the 1080x1920 frame, feet on the floor at y=FY (1400), sizes in px; z in px, + is
   towards the viewer. Inside cam(...) every *3 function and every figure is a lit, solid object; 2D paint (bg, beam, halo, rays, bokeh, stars) called
   inside cam is the far backdrop; 2D paint after cam (bubble, tag, stat, caption) lies on top. Guide: README.md */
const FOX3='#FF4F22';const FY=1400,X3=x=>(x-540)/100,Y3=y=>(FY-y)/100,V=(x,y,z=0)=>new THREE.Vector3(x,y,z),PI=Math.PI;
let R3,S3,C3,KEY,RIM,HEMI,CATCH,NOW=0,FONT3,LAST=null;const POOL={},CNT={},MATS={},GEO={};
function init3(){R3=new THREE.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true});R3.setSize(W,H,false);R3.setClearColor(0,0);R3.shadowMap.enabled=true;R3.shadowMap.type=THREE.PCFSoftShadowMap;R3.toneMapping=THREE.NeutralToneMapping;R3.toneMappingExposure=.9;
 S3=new THREE.Scene();S3.environment=new THREE.PMREMGenerator(R3).fromScene(new THREE.RoomEnvironment(),.03).texture;S3.environmentIntensity=.42;
 C3=new THREE.PerspectiveCamera(30,W/H,4,400);KEY=new THREE.DirectionalLight('#fff3dc',2.5);KEY.castShadow=true;KEY.shadow.mapSize.set(2048,2048);KEY.shadow.bias=-.0006;KEY.shadow.normalBias=.03;KEY.shadow.radius=6;RIM=new THREE.DirectionalLight('#ffd9f2',2.2);HEMI=new THREE.HemisphereLight('#ffffff','#c9a6ff',.8);
 for(const l of[KEY,RIM,HEMI]){l.layers.enableAll();S3.add(l)}S3.add(KEY.target,RIM.target);
 CATCH=new THREE.Mesh(new THREE.PlaneGeometry(300,300),new THREE.ShadowMaterial({color:'#1b0b3a',opacity:.34}));CATCH.rotation.x=-PI/2;CATCH.position.y=.012;CATCH.receiveShadow=true;S3.add(CATCH);FONT3=new THREE.Font(MONT3)}
/* ---------- materials and shapes ---------- */
function mat(col,o={}){const k=col+JSON.stringify(o);if(!MATS[k]){const{r=.5,m=0,glow=0,op=1,coat=0,...x}=o;const M=coat?THREE.MeshPhysicalMaterial:THREE.MeshStandardMaterial;const q={color:col,roughness:r,metalness:m,...x};if(coat){q.clearcoat=coat;q.clearcoatRoughness=.12}if(glow){q.emissive=col;q.emissiveIntensity=glow}if(op<1){q.transparent=true;q.opacity=op;q.depthWrite=false}MATS[k]=new M(q)}return MATS[k]}
const chrome=(c='#e9edf5')=>mat(c,{r:.16,m:1,envMapIntensity:2.4}),gold=()=>mat('#ffc01f',{r:.26,m:.35,coat:.6,envMapIntensity:1.6}),china=(c='#fffaf0')=>mat(c,{r:.22,coat:1}),glass=(c='#e8f6ff',op=.28)=>mat(c,{r:.05,m:.1,op,envMapIntensity:3,side:2});
function mesh(g,m,o={}){const q=new THREE.Mesh(g,m);q.castShadow=!o.noshadow&&!m.transparent;q.receiveShadow=!m.transparent;if(o.p)q.position.set(...o.p);if(o.r)q.rotation.set(...o.r);if(o.s)Array.isArray(o.s)?q.scale.set(...o.s):q.scale.setScalar(o.s);return q}
const geo=(k,f)=>GEO[k]||(GEO[k]=f());
const G={ball:()=>geo('ball',()=>new THREE.SphereGeometry(1,40,28)),cyl:()=>geo('cyl',()=>new THREE.CylinderGeometry(1,1,1,36)),cone:()=>geo('cone',()=>new THREE.ConeGeometry(1,1,32)),half:()=>geo('half',()=>new THREE.SphereGeometry(1,36,18,0,PI*2,0,PI/2)),
 box:(w,h,d,r=.12)=>geo(`b${w},${h},${d},${r}`,()=>new THREE.RoundedBoxGeometry(w,h,d,5,Math.min(r,w/2.01,h/2.01,d/2.01))),
 lathe:(pts,a=0,l=PI*2)=>geo('l'+JSON.stringify([pts,a,l]),()=>new THREE.LatheGeometry(new THREE.SplineCurve(pts.map(p=>new THREE.Vector2(...p))).getPoints(48),56,a,l)),
 turn:(pts)=>geo('t'+JSON.stringify(pts),()=>new THREE.LatheGeometry(pts.map(p=>new THREE.Vector2(...p)),56)),
 torus:(R,r,a=PI*2)=>geo(`o${R},${r},${a}`,()=>new THREE.TorusGeometry(R,r,18,60,a)),
 tube:(pts,r)=>geo('u'+JSON.stringify([pts,r]),()=>new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),40,r,12)),
 ear:()=>geo('ear',()=>new THREE.LatheGeometry([[0,1],[.09,.97],[.17,.88],[.45,.42],[.72,.12],[.8,-.1],[0,-.1]].reverse().map(p=>new THREE.Vector2(...p)),32))};
function grp(...a){const g=new THREE.Group();a.flat().forEach(q=>q&&g.add(q));return g}
/* a canvas painted with the flat kit, used as a texture: tex('key',w,h,()=>{...2D paint...}) */
function tex(k,w,h,f){return geo('x'+k,()=>{const q=new OffscreenCanvas(w,h),o=c;c=q.getContext('2d');f();c=o;const t=new THREE.CanvasTexture(q);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t})}
/* pool: get(key, make) returns an object kept between frames; everything not asked for in this cam() call is hidden */
function get(k,make){const i=CNT[k]=(CNT[k]||0)+1,a=POOL[k]||(POOL[k]=[]);if(!a[i-1]){a[i-1]=make();S3.add(a[i-1])}a[i-1].visible=true;return a[i-1]}
/* a place that never changes. bg:true = slightly out of focus, behind everything else */
function set3(k,make,bg=false){const g=get('set'+k,()=>{const q=make();if(bg)q.traverse(m=>m.layers.set(1));return q});return g}
function put(k,make,x,y,o={}){const g=get(k,make);g.position.set(X3(x),Y3(y),(o.z||0)/100);const s=o.s===undefined?1:o.s;Array.isArray(s)?g.scale.set(...s):g.scale.setScalar(Math.max(.0001,s));g.rotation.set(o.pitch||0,o.turn||0,-(o.r||0));return g}
/* ---------- camera: cam(x,y,zoom,draw,{yaw,pitch,r,dof,still,floor}) ---------- */
cam=function(x,y,s,f,o={}){if(typeof o=='number')o={r:o};for(const k in CNT)CNT[k]=0;for(const k in POOL)POOL[k].forEach(q=>q.visible=false);
 c.save();c.translate(540,960);c.scale(s,s);c.translate(-x,-y);f();c.restore();
 const yaw=(o.yaw||0)+(o.still?0:wob(NOW,.55)*.05),p=o.pitch===undefined?.13:o.pitch,d=9.6/s/Math.tan(PI/12),tg=V(X3(x),Y3(y),0);C3.position.set(tg.x+d*Math.sin(yaw)*Math.cos(p),tg.y+d*Math.sin(p),d*Math.cos(yaw)*Math.cos(p));C3.up.set(Math.sin(o.r||0),Math.cos(o.r||0),0);C3.lookAt(tg);C3.updateMatrixWorld();
 const q=(o.shadow||12.5)/Math.min(s,1.6)+1,L=KEY.shadow.camera;L.left=L.bottom=-q;L.right=L.top=q;L.near=1;L.far=70;L.updateProjectionMatrix();KEY.target.position.copy(tg);KEY.position.set(tg.x-7,tg.y+24,17);RIM.target.position.copy(tg);RIM.position.set(tg.x+10,tg.y+9,-15);KEY.color.set(o.key||'#fff3dc');RIM.color.set(o.rim||'#ffd9f2');HEMI.groundColor.set(o.bounce||'#b79cff');
 const paint=(layer,k,blur)=>{R3.setSize(W*k,H*k,false);C3.layers.set(layer);R3.render(S3,C3);c.save();c.setTransform(1,0,0,1,0,0);if(blur)c.filter=`blur(${blur}px)`;if(blur)c.drawImage(R3.domElement,-8,-14,W+16,H+28);else c.drawImage(R3.domElement,0,0,W,H);c.restore()};
 CATCH.visible=o.floor!==false;if(S3.children.some(m=>m.visible&&hasBg(m)))paint(1,.6,(o.dof===undefined?4:o.dof));paint(0,1,0)};
const BGC=new WeakMap();function hasBg(m){if(!BGC.has(m)){let b=false;m.traverse(q=>{if(q.isMesh&&q.layers.mask==2)b=true});BGC.set(m,b)}return BGC.get(m)}
/* screen position (px) of a world point of the last camera, for bubble tails and labels */
function scr(x,y,z=0){const v=V(X3(x),Y3(y),z/100).project(C3);return[(v.x+1)*540,(1-v.y)*960]}
/* ---------- figures: same options as the flat fig ---------- */
fox=(function(){const q=(t,o)=>fig({fox:true,C:FOX3,belly:true,legc:'#E8321A',t,glove:'#8E1230',...o});return q})();
const HM=1.34,HB=-556;           // head size, neck height in figure px
const fv=(q,z=0)=>V(q[0]/100,-q[1]/100,z/100);
function limb(g,k,rs,m){for(let i=0;i<2;i++){const q=mesh(G.cyl(),m);g.add(q);g.u[k+i]=q}for(let i=0;i<3;i++){const q=mesh(G.ball(),m,{s:rs[i]});g.add(q);g.u[k+'j'+i]=q}g.u[k+'r']=rs}
const UP=V(0,1,0);function poseLimb(g,k,P){const rs=g.u[k+'r'];for(let i=0;i<2;i++){const a=P[i],b=P[i+1],q=g.u[k+i],d=b.clone().sub(a),L=d.length()||.001;q.position.copy(a).addScaledVector(d,.5);q.scale.set((rs[i]+rs[i+1])/2,L,(rs[i]+rs[i+1])/2);q.quaternion.setFromUnitVectors(UP,d.normalize())}for(let i=0;i<3;i++)g.u[k+'j'+i].position.copy(P[i])}
const onFace=(x,y,R=62,k=1.5)=>[x/100,y/100,(Math.sqrt(Math.max(0,R*R-x*x-y*y))*.96+k)/100];
function mouthLines(place,m,r=.034){const L={smile:[[-20,-22],[-11,-30],[0,-33],[11,-30],[20,-22]],sad:[[-18,-36],[-9,-28],[0,-25],[9,-28],[18,-36]],wob:[[-20,-28],[-12,-23],[-4,-31],[4,-23],[12,-31],[20,-26]],smirk:[[-14,-30],[0,-32],[12,-27],[22,-18]],flat:[[-18,-28],[-9,-24],[0,-30],[9,-24],[18,-28]]},u={};for(const k in L)u[k]=mesh(G.tube(L[k].map(q=>place(...q)),r),m,{noshadow:true});return u}
const TAILG=()=>geo('tail',()=>{const cv=new THREE.CubicBezierCurve3(V(0,0,-.2),V(1.9,.2,-.7),V(2.7,1.3,-.5),V(1.75,3.1,-.3)),N=170,Mm=72,P=[],Cc=[],I=[],o=new THREE.Color(FOX3),w=new THREE.Color('#fff6e0');const F=cv.computeFrenetFrames(N);for(let i=0;i<=N;i++){const u=i/N,p=cv.getPointAt(u),R=.13+.66*Math.pow(Math.sin(PI*Math.min(1,Math.pow(u,1.05))),.8)*(1-.12*u);const r=i==N?0:R*(u>.93?Math.sqrt(Math.max(0,1-Math.pow((u-.93)/.07,2)))*.9+.1:1);for(let j=0;j<=Mm;j++){const a=j/Mm*2*PI,q=p.clone().addScaledVector(F.normals[i],Math.cos(a)*r).addScaledVector(F.binormals[i],Math.sin(a)*r);P.push(q.x,q.y,q.z);const k=u>.69+.045*(1+Math.sin(j/Mm*2*PI*6))*.7?w:o;Cc.push(k.r,k.g,k.b);if(i<N&&j<Mm){const A=i*(Mm+1)+j;I.push(A,A+1,A+Mm+1,A+1,A+Mm+2,A+Mm+1)}}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(Cc,3));g.setIndex(I);g.computeVertexNormals();return g});
const tailMat=()=>MATS.tail||(MATS.tail=new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,side:2}));
function buildFig(o){const g=new THREE.Group();g.u={};const C=mat(o.C,{r:.62}),K=o.fox?mat(o.C,{r:.62}):mat(o.K||'#FFD3A8',{r:.55}),leg=mat(o.legc||o.C,{r:.65}),sl=o.fox?C:mat(o.sl||o.C,{r:.62}),D=mat(INK,{r:.35}),cream=mat('#FFF3DC',{r:.6}),glove=mat(o.glove||'#8E1230',{r:.5}),HC=mat(o.HC||INK,{r:.55});
 // body
 const body=grp();g.body=body;g.add(body);const prof=[[.02,2.62],[.40,2.70],[.55,2.95],[.52,3.45],[.56,4.1],[.63,4.75],[.60,5.05],[.42,5.30],[.17,5.45]];body.add(mesh(G.lathe(prof),o.stripe?stripes(o.C,o.stripe):C,{s:[1,1,.76]}));
 if(!o.fox){body.add(mesh(G.lathe([[.02,2.58],[.42,2.64],[.565,2.9],[.55,3.2],[.53,3.34]]),leg,{s:[1.02,1,.8]}));body.add(mesh(G.torus(.53,.045),D,{p:[0,3.33,0],r:[PI/2,0,0],s:[1,.78,1]}))}
 if(o.dress)body.add(mesh(G.lathe([[.5,3.6],[.8,2.7],[1.05,2.05],[1.0,2.0]]),C,{s:[1,1,.8]}));
 if(o.belly)body.add(mesh(G.ball(),cream,{p:[0,4.0,.17],s:[.40,1.12,.36]}));
 if(o.apron){const A=mat(o.apron,{r:.7});body.add(mesh(G.lathe([[.60,2.2],[.61,2.9],[.565,3.45],[.60,4.1],[.655,4.7]],-1.0,2.0),MATS['ap'+o.apron]||(MATS['ap'+o.apron]=Object.assign(A.clone(),{side:2})),{s:[1.02,1,.82]}))}
 if(o.bow){const B=mat(o.bow,{r:.45});for(const q of[-1,1])body.add(mesh(G.cone(),B,{p:[q*.17,5.18,.5],r:[0,0,q*PI/2],s:[.17,.34,.1]}));body.add(mesh(G.ball(),B,{p:[0,5.18,.53],s:.1}))}
 if(o.collar)body.add(mesh(G.torus(.3,.09),mat(o.collar,{r:.6}),{p:[0,5.3,.05],r:[PI/2-.2,0,0]}));
 if(o.camera){const q=grp(mesh(G.box(1.0,.68,.42,.12),D),mesh(G.cyl(),chrome(),{p:[0,0,.26],r:[PI/2,0,0],s:[.27,.22,.27]}),mesh(G.cyl(),mat('#2ad4ff',{r:.06,coat:1}),{p:[0,0,.36],r:[PI/2,0,0],s:[.2,.08,.2]}),mesh(G.box(.24,.14,.2,.04),mat('#ff4a3d'),{p:[-.28,.38,0]}));q.position.set(0,3.95,.66);q.rotation.x=-.08;body.add(q);for(const s of[-1,1])body.add(mesh(G.tube([[s*.42,4.2,.62],[s*.46,4.8,.52],[s*.34,5.32,.2]],.035),D))}
 // limbs
 if(!o.nolegs){limb(g,'l0',[.21,.21,.21],leg);limb(g,'l1',[.21,.21,.21],leg);for(const k of[0,1]){const sh=grp(mesh(G.ball(),mat(o.shoe||(o.fox?'#8E1230':'#ffffff'),{r:.4}),{p:[0,.12,.14],s:[.27,.2,.42]}),!o.fox&&mesh(G.ball(),mat(FX,{r:.5}),{p:[0,.03,.14],s:[.285,.1,.44]}));g.add(sh);g.u['s'+k]=sh}}
 limb(g,'a0',[.17,.17,.17],sl);limb(g,'a1',[.17,.17,.17],sl);for(const k of[0,1]){const M=o.fox?glove:K,h=grp(mesh(G.ball(),M,{s:[.23,.25,.2]}),mesh(G.ball(),M,{p:[k?-.18:.18,.08,.08],s:[.085,.14,.085],r:[0,0,k?.6:-.6]}));if(!o.fox)h.add(mesh(G.cyl(),sl,{p:[0,0,0],s:.001}));g.add(h);g.u['h'+k]=h}
 body.add(mesh(G.cyl(),o.fox?C:K,{p:[0,5.5,0],s:[.18,.45,.18]}));
 if(o.fox){const tl=grp(mesh(TAILG(),tailMat()));tl.position.set(.05,3.0,-.28);g.add(tl);g.tail=tl}
 // head
 const h=grp();g.head=h;h.position.set(0,-HB/100,0);h.scale.setScalar(HM);const f=grp();f.position.y=.62;h.add(f);g.add(h);g.f=f;const E=g.eyes=[],B=g.brows=[];
 const dr='#8E1230',Q=o.fox?onSnout:onFace;
 if(o.fox){f.add(mesh(G.ball(),C,{s:[.72,.61,.6]}));for(const q of[-1,1]){f.add(mesh(G.ball(),C,{p:[q*.40,-.14,.1],s:[.44,.35,.42]}),mesh(G.ball(),cream,{p:[q*.36,-.22,.2],s:[.43,.31,.37]}),mesh(G.cone(),cream,{p:[q*.86,-.12,.04],r:[0,0,-q*1.42],s:[.23,.52,.18]}),mesh(G.cone(),cream,{p:[q*.76,-.32,.06],r:[0,0,-q*1.85],s:[.17,.4,.15]}));const e=grp(mesh(G.ear(),C,{s:[.44,.78,.24]}),mesh(G.ear(),mat(dr,{r:.7}),{p:[0,.03,.075],s:[.28,.58,.17]}),mesh(G.ball(),D,{p:[0,.73,-.01],s:[.075,.11,.06]}));e.position.set(q*.42,.46,-.02);e.rotation.z=-q*.26;f.add(e);g['ear'+q]=e}
  f.add(mesh(G.ball(),cream,{p:[0,-.24,.6],s:[.34,.235,.42]}),mesh(G.ball(),C,{p:[0,-.10,.52],s:[.2,.17,.42]}),mesh(G.ball(),mat('#1c0b24',{r:.12,coat:1}),{p:[0,-.09,1.0],s:[.125,.095,.09]}));g.jaw=mesh(G.ball(),cream,{p:[0,-.4,.56],s:[.24,.12,.32]});g.op=mesh(G.ball(),mat('#7a0a28',{r:.5}),{p:[0,-.38,.66],s:[.2,.15,.27]});g.to=mesh(G.ball(),mat('#ff7f92',{r:.45}),{p:[0,-.45,.72],s:[.13,.06,.18]});f.add(g.jaw,g.op,g.to);g.fang=[-.13,.15].map(x=>{const q=mesh(G.cone(),mat('#fff',{r:.2}),{p:[x,-.40,.86],r:[PI,0,0],s:[.034,.1,.03]});f.add(q);return q})}
 else{f.add(mesh(G.ball(),K,{s:[.63,.66,.6]}));for(const q of[-1,1])f.add(mesh(G.ball(),K,{p:[q*.62,-.02,-.02],s:[.1,.15,.09]}),mesh(G.ball(),mat(o.cheek||'#ff9d8a',{r:.7}),{p:[q*.37,-.19,.425],s:[.12,.085,.05],r:[0,q*.6,0]}));f.add(mesh(G.ball(),K,{p:[0,-.06,.62],s:[.105,.095,.1]}));g.op=mesh(G.ball(),mat('#7a0a28',{r:.5}),{p:[0,-.3,.49],s:[.18,.13,.07]});g.to=mesh(G.ball(),mat('#ff7f92',{r:.45}),{p:[0,-.36,.52],s:[.11,.05,.05]});f.add(g.op,g.to);
  if(o.stache)for(const q of[-1,1])f.add(mesh(G.ball(),HC,{p:[q*.16,-.2,.6],r:[.1,q*.35,-q*.28],s:[.2,.075,.08]}));hair3(f,o,HC)}
 for(const q of[-1,1]){const fx=o.fox,e=grp(),W0=mat('#ffffff',{r:.12,coat:1}),R=fx?.215:.175;e.add(mesh(G.ball(),W0,{s:[R,fx?R:R*1.18,R*.75],noshadow:true}));const pu=grp();if(fx)pu.add(mesh(G.ball(),mat('#ffb400',{r:.2}),{s:[.12,.12,.05],noshadow:true}));pu.add(mesh(G.ball(),mat('#160718',{r:.08,coat:1}),{p:[0,0,fx?.025:0],s:fx?[.068,.09,.045]:[.092,.105,.05],noshadow:true}),mesh(G.ball(),mat('#fff',{glow:1}),{p:[.035,.045,.055],s:.026,noshadow:true}));e.add(pu);e.pu=pu;e.R=R;
  const lid=mesh(G.half(),MATS['lid'+o.C]||(MATS['lid'+o.C]=Object.assign((fx?C:K).clone(),{side:2})),{s:[R*1.07,R*1.1*(fx?1:1.16),R*.86],noshadow:true});if(!fx)lid.material=MATS['lk'+o.K]||(MATS['lk'+o.K]=Object.assign(K.clone(),{side:2}));e.add(lid);e.lid=lid;e.position.set(...(fx?[q*.275,.13,.465]:[q*.235,.05,.505]));f.add(e);E.push(e);
  const ha=mesh(G.tube([[-.14,-.03,0],[-.07,.07,.03],[0,.105,.04],[.07,.07,.03],[.14,-.03,0]],.036),D,{noshadow:true});ha.position.set(...(fx?[q*.275,.13,.62]:[q*.235,.04,.575]));f.add(ha);e.ha=ha;
  const b=mesh(G.tube([[-.15,-.02,0],[0,.02,.035],[.15,-.02,0]],fx?.045:.04),fx?mat(dr):HC,{noshadow:true});b.position.set(...(fx?[q*.28,.40,.55]:[q*.24,.33,.545]));f.add(b);b.b0=b.position.y;b.q=q;B.push(b)}
 g.ml=mouthLines(Q,D,o.fox?.032:.03);for(const k in g.ml)f.add(g.ml[k]);
 if(o.hat){const s=mat('#ffedb8',{r:.8}),q=grp(mesh(G.turn([[.02,.03],[.6,.03],[1.02,-.03],[1.06,.02],[1.0,.07],[.6,.1],[.02,.1]]),s),mesh(G.turn([[.62,.05],[.6,.35],[.52,.62],[.38,.72],[.12,.67],[0,.66]]),s),mesh(G.turn([[.655,.08],[.65,.28],[.6,.28]]),mat(FX,{r:.5})));q.position.set(0,.33,-.04);q.rotation.x=-.12;f.add(q)}
 if(o.shades){const S=mat('#140a1c',{r:.05,coat:1}),q=grp(mesh(G.box(.46,.3,.1,.1),S,{p:[-.25,0,0],r:[0,-.2,0]}),mesh(G.box(.46,.3,.1,.1),S,{p:[.25,0,0],r:[0,.2,0]}),mesh(G.box(.2,.06,.06,.03),S,{p:[0,.05,.03]}));q.position.set(0,.06,.68);f.add(q);g.sh=q}
 if(o.halo){g.ho=mesh(G.torus(.5,.055),mat('#ffe04a',{glow:.9}),{r:[PI/2-.25,0,0],noshadow:true});f.add(g.ho)}
 g.dr=[0,1,2].map(()=>{const q=mesh(G.ball(),mat('#6fe0ff',{r:.05,coat:1}),{noshadow:true});f.add(q);return q});return g}
const onSnout=(x,y)=>{const X=x*1.25,Yy=(y+22)*.8-20,a=1-Math.pow(X/34,2)-Math.pow((Yy+24)/23.5,2);return[X/100,Yy/100-.06,.6+.42*Math.sqrt(Math.max(.02,a*.9))+.0]};
function stripes(a,b){const k='st'+a+b;return MATS[k]||(MATS[k]=new THREE.MeshStandardMaterial({roughness:.65,map:tex(k,16,256,()=>{c.fillStyle=a;c.fillRect(0,0,16,256);c.fillStyle=b;for(let i=0;i<8;i++)c.fillRect(0,i*32,16,13)})}))}
function hair3(f,o,M){const h=o.hair||'short',b=(x,y,z,r)=>f.add(mesh(G.ball(),M,{p:[x,y,z],s:r}));const cap=(k=1.07,th=.56,rx=-.42)=>f.add(mesh(geo('cap'+th,()=>new THREE.SphereGeometry(1,40,24,0,PI*2,0,PI*th)),MATS['hs'+o.HC]||(MATS['hs'+o.HC]=Object.assign(M.clone(),{side:2})),{s:[.63*k,.67*k,.62*k],r:[rx,0,0],p:[0,.01,-.01]}));
 if(h=='curl'){cap(1.05);for(let i=0;i<26;i++){const a=i*2.399,q=i/26,y=.72-.75*q,r=Math.sqrt(Math.max(0,.5-y*y*.55))*.93;const z=Math.cos(a)*r;if(z>.25&&y<.42)continue;b(Math.sin(a)*r,y,z*.95-.03,.19+.05*rnd(i))}for(const q of[[-.36,.5,.36],[-.12,.58,.42],[.14,.6,.41],[.38,.5,.34]])b(...q,.19)}
 else if(h=='afro'){for(let i=0;i<40;i++){const a=i*2.399,y=1-i/40*1.5,r=Math.sqrt(Math.max(0,1-y*y))*.72;const z=Math.cos(a)*r;if(z>.3&&y<.62)continue;b(Math.sin(a)*r,y*.72+.12,z-.08,.3)}}
 else if(h=='spike'){cap(1.05);for(let i=0;i<13;i++){const a=i*2.399,r=.42*Math.sqrt(i/13);f.add(mesh(G.cone(),M,{p:[Math.sin(a)*r*1.1,.72-r*.35,Math.cos(a)*r-.05],r:[Math.cos(a)*r*1.3-.1,0,-Math.sin(a)*r*1.6],s:[.17,.42,.17]}))}}
 else{cap(1.08,.56,-.4);if(h=='bun')b(0,.8,-.14,.3);if(h=='buns'){b(-.46,.62,-.05,.27);b(.46,.62,-.05,.27)}if(h=='long'){f.add(mesh(G.ball(),M,{p:[0,-.35,-.28],s:[.66,.85,.34]}));for(const q of[-1,1])f.add(mesh(G.ball(),M,{p:[q*.58,-.3,.0],s:[.15,.62,.24]}))}for(const q of[-1,1])b(q*.6,.02,.05,.12)}}
fig=function(o){o={C:YL,...o};const f=o.f||{},t=o.t||0,key='fig'+[o.fox,o.C,o.K,o.HC,o.hair,o.stache,o.apron,o.bow,o.hat,o.camera,o.shades,o.halo,o.stripe,o.dress,o.legc,o.sl,o.glove,o.belly,o.collar,o.nolegs,o.shoe].join('|');
 const g=get(key,()=>buildFig(o)),s=o.s||1,seed=o.seed||0;g.position.set(X3(o.x),Y3(o.y)+(o.jump||0)*s/100,(o.z||0)/100);g.scale.set(s*(o.flip?-1:1),s,s);const lx=cl(f.lx||0,-1.2,1.2),ly=cl(f.ly||0,-1.2,1.2);g.rotation.set(0,o.turn===undefined?lx*.16:o.turn,-(o.rot||0));
 const br=wob(t,3,seed)*4,S=-520+br;g.body.position.y=-br/100;
 const ik=(sx,sy,hx,hy,L,side)=>{const dx=hx-sx,dy=hy-sy,D=Math.max(8,Math.min(Math.hypot(dx,dy),2*L-3)),a=Math.atan2(dy,dx),q=Math.acos(D/(2*L)),p=[a+q,a-q].map(k=>[sx+L*Math.cos(k),sy+L*Math.sin(k)]),el=(p[0][0]*side>p[1][0]*side)?p[0]:p[1];return[[sx,sy],el,[sx+D*Math.cos(a),sy+D*Math.sin(a)]]};
 if(!o.nolegs){const wk=o.walk;let legs,z=[[0,4,4],[0,4,4]];if(o.sit){legs=[[[-26,-290],[-40,-262],[-42,-20]],[[26,-290],[40,-262],[42,-20]]];z=[[0,150,140],[0,150,140]]}else if(wk!==undefined)legs=[0,PI].map((p,i)=>{const a=Math.sin(wk+p),b=Math.max(0,Math.cos(wk+p));return[[i?20:-20,-300],[a*62+12,-160-b*22],[a*92-b*14,-16-b*46]]});else legs=[[[-25,-300],[-30,-160],[-34,-18]],[[25,-300],[30,-160],[34,-18]]];
  legs.forEach((l,i)=>{const P=l.map((q,j)=>fv(q,z[i][j]));poseLimb(g,'l'+i,P);const h=g.u['s'+i];h.position.copy(P[2]).add(V(0,-.17,0));h.rotation.set(0,wk!==undefined?PI/2*.8:(i?.25:-.25),0)})}
 const Lh=o.lh||[-96,-300],Rh=o.rh||[96,-300],hz=q=>q[2]!==undefined?q[2]:o.af?95:(Math.abs(q[0])<62&&q[1]>-560?92:34),aL=ik(-56,S+20,Lh[0],Lh[1]+br*.5,124,o.eL||-1),aR=ik(56,S+20,Rh[0],Rh[1]+br*.5,124,o.eR||1),W3=[];
 [aL,aR].forEach((a,i)=>{const z=hz(i?Rh:Lh),P=[fv(a[0],0),fv(a[1],z*.45+6),fv(a[2],z)];poseLimb(g,'a'+i,P);const h=g.u['h'+i];h.position.copy(P[2]);const d=P[2].clone().sub(P[1]);h.rotation.set(0,0,Math.atan2(-d.x,d.y));W3.push(P[2])});
 if(g.tail){g.tail.rotation.z=wob(t,4.2)*.09;g.tail.rotation.y=wob(t,2.1)*.12}
 const h=g.head;h.position.y=(-HB-(f.dy||0)-br*1.2)/100;h.rotation.set(-ly*-.0+(f.dy?f.dy*.018:0)-(-ly)*.16,lx*.42,-(o.tilt||0)*1.25);
 const open=f.open>.06?Math.min(1,f.open):0,bl=!o.fox&&((t+seed*1.7)%3.3)<.1||o.fox&&((t+1.1)%4.1)<.09;
 g.eyes.forEach((e,i)=>{const q=i?1:-1,hp=!!f.happy;e.visible=!hp;e.ha.visible=hp;const k=f.wide?1.22:1;e.scale.set(k,k*(bl?.12:1),k);const m=e.R;e.pu.position.set((lx*.4+(0))*m*.8,-ly*m*.5,m*.70*(1-.12*Math.abs(lx)));e.pu.rotation.set(ly*.4,lx*.45,0);e.pu.scale.setScalar(f.wide?.72:1);
  const L=e.lid;L.visible=o.fox?!f.wide:!!(f.brow>.4);if(o.fox){L.rotation.set(f.sad?.1:(f.ang?.52:.30),0,f.sad?-q*-.35:q*(f.ang?.42:.2))}else L.rotation.set(.12,0,q*.12)});
 g.brows.forEach(b=>{const q=b.q;b.visible=!(o.shades&&!o.fox);const up=(f.wide?.13:0);b.position.y=b.b0+up-(f.ang&&o.fox?.05:0)+(o.hat&&!o.fox?-.03:0);b.rotation.z=o.fox?(f.wide?-q*.25:f.sad?-q*.4:q*(f.ang?.5:.25)):q*(f.brow||0)*.42-(f.wide?q*.12:0)});
 const m=f.m||'smile';for(const k in g.ml)g.ml[k].visible=!open&&k==m;if(m=='o'&&!open)g.ml.smile.visible=false;
 if(o.fox){const w=open||(m=='o'?.5:0);g.op.visible=g.to.visible=w>0;g.op.scale.y=.05+.17*w;g.op.position.y=-.38-.05*w;g.to.position.y=-.45-.10*w;g.jaw.position.y=-.4-.16*w;g.fang.forEach((q,i)=>q.visible=w>0||(i==1&&m=='smile'))}
 else{const w=open||(m=='o'?.55:0);g.op.visible=w>0;g.to.visible=w>.35;g.op.scale.set(m=='o'&&!open?.11:.18,.03+.13*w,.07);g.to.position.y=-.31-.09*w}
 if(g.ho)g.ho.position.set(0,1.42+wob(t,3)*.05,0);
 g.dr.forEach((q,i)=>{q.visible=!!f.sweat;const k=(t*1.7+i*.33)%1;q.position.set([-.82,.84,-.66][i]*(1+k*.25),.5+.2*k-k*k*.6,.2);q.scale.set(.07*(1.2-k),.11*(1.2-k),.07*(1.2-k))});
 g.updateMatrixWorld(true);if(o.hold){const w=W3.map(p=>p.clone().applyMatrix4(g.matrixWorld));o.hold(...w.map(p=>({x:p.x*100+540,y:FY-p.y*100,z:p.z*100,s})))}return g};
/* ---------- type ---------- */
function glyph(ch,depth,bev){return geo('g'+ch+depth+bev,()=>{const g=new THREE.TextGeometry(ch,{font:FONT3,size:1,depth,curveSegments:8,bevelEnabled:true,bevelThickness:bev,bevelSize:bev*.7,bevelSegments:4});return g})}
const adv=ch=>ch==' '?.3:(MONT3.glyphs[ch]||{ha:600}).ha/1000;
/* solid letters. size = letter height in px (em). each:(i,ch)=>({x,y,z,r,s,col}) moves or recolours single letters */
function text3(s,x,y,size,col,o={}){const tot=[...s].reduce((a,q)=>a+adv(q),0),k=size/100,dp=o.depth===undefined?.16:o.depth;let q=o.a=='left'?0:-tot/2;[...s].forEach((ch,i)=>{const w=adv(ch);if(ch!=' '){const e=o.each?o.each(i,ch)||{}:{},cc=e.col||col,sc=e.s===undefined?1:e.s;if(sc>0.01){const m=get('txt'+ch+cc+dp+(o.m||''),()=>grp(mesh(glyph(ch,dp,.035),o.m=='gold'?gold():mat(cc,{r:.3,coat:.6,glow:.32}),{p:[-w/2,-.36,0]})));m.position.set(X3(x)+(q+w/2)*k+(e.x||0)/100,Y3(y)-(e.y||0)/100,((o.z||0)+(e.z||0))/100);m.scale.setScalar(k*sc);m.rotation.set(o.pitch||0,(o.turn||0)+(e.turn||0),-(o.r||0)-(e.r||0))}}q+=w});return tot*size}
/* ---------- props ---------- */
function coin3(x,y,r,spin=0,z=0){const g=put('coin',()=>{const q=grp(mesh(G.cyl(),gold(),{r:[PI/2,0,0],s:[1,.2,1]}),mesh(G.torus(.9,.09),gold(),{p:[0,0,.09]}),mesh(G.torus(.9,.09),gold(),{p:[0,0,-.09]}));for(const s of[1,-1]){const e=mesh(glyph('€',.1,.02),mat('#d97a00',{r:.35}),{s:1.25});e.position.set(-.42*s,-.45,.02*s);e.rotation.y=s>0?0:PI;q.add(e)}return q},x,y,{s:r/100,z,turn:spin});return g}
function cup3(x,y,w,o={}){const col=o.col||'#fffaf0',st=o.stripe||FX;return put('cup'+col+st+(o.empty?1:0)+(o.nosaucer?1:0),()=>{const m=china(col),q=grp(mesh(G.turn([[0,.06],[.2,.05],[.24,.08],[.36,.2],[.46,.42],[.5,.66],[.485,.67],[.46,.64],[.42,.42],[.33,.24],[0,.18]]),m),mesh(G.turn([[.432,.34],[.468,.42],[.472,.45],[.44,.45]]),mat(st,{r:.25,coat:1})),mesh(G.torus(.15,.045),m,{p:[.58,.4,0],s:[1,1.15,1]}));if(!o.empty)q.add(mesh(G.cyl(),mat('#6b2c12',{r:.25}),{p:[0,.585,0],s:[.462,.02,.462]}),mesh(G.torus(.40,.05),mat('#d08a45',{r:.4}),{p:[0,.59,0],r:[PI/2,0,0],s:[1,1,.25]}));if(!o.nosaucer)q.add(mesh(G.turn([[0,0],[.35,0],[.78,.09],[.80,.12],[.76,.12],[.36,.05],[0,.05]]),m),mesh(G.torus(.70,.018),mat(st),{p:[0,.098,0],r:[PI/2,0,0]}));return q},x,y,{s:w/100,...o})}
function steam3(t,x,y,s=1,z=0){for(let i=0;i<7;i++){const k=(t*.45+i/7)%1,g=put('steam',()=>grp(mesh(G.ball(),mat('#ffffff',{op:.16,r:1}),{noshadow:true})),x+Math.sin(k*7+i*2)*20*s+(i%3-1)*24*s,y-k*150*s,{z,s:(.12+.24*k)*s*Math.sin(k*PI)+.001})}}
function box3(x,y,w,h,d,col,o={}){return put(`bx${w},${h},${d},${col},${o.rad||12}`,()=>grp(mesh(G.box(w/100,h/100,d/100,(o.rad||12)/100),typeof o.mat=='function'?o.mat():mat(col,{r:.55}))),x,y,o)}
/* a flat card, sheet or sign with real thickness, painted with the flat kit: draw(w,h) in px */
function card3(k,x,y,w,h,draw,o={}){return put('card'+k,()=>{const m=new THREE.MeshStandardMaterial({map:tex('card'+k,w*2,h*2,()=>{c.scale(2,2);draw(w,h)}),roughness:.6}),q=grp(mesh(G.box(w/100,h/100,(o.d||14)/100,.05),mat(o.edge||'#fffaf0',{r:.6})),mesh(new THREE.PlaneGeometry(w/100-.06,h/100-.06),m,{p:[0,0,(o.d||14)/200+.004],noshadow:true}));return q},x,y,o)}
function confetti3(t,t0,x,y,n=46,cols=[YL,FX,'#ffffff','#18C08F','#4f8bff']){const u=t-t0;if(u<0||u>2.2)return;for(let i=0;i<n;i++){const a=rnd(i)*6.283,v=5+rnd(i+50)*8;put('cf'+i%5,()=>grp(mesh(G.box(.26,.15,.03,.012),mat(cols[i%5],{r:.4}))),x+Math.cos(a)*v*u*62,y-(Math.abs(Math.sin(a))*v*1.25*u-5.4*u*u)*62,{z:(rnd(i+9)-.3)*500,r:u*(4+rnd(i)*8),turn:u*9+i,pitch:u*7*rnd(i+3)})}}
/* ---------- transitions: each shot is drawn once per frame, then moved, so pans get real motion blur at no cost ---------- */
const SHOTC=[];function shot(k,t,n){const q=SHOTC[n]||(SHOTC[n]=new OffscreenCanvas(W,H)),o=c;c=q.getContext('2d',{willReadFrequently:true});c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.clearRect(0,0,W,H);c.save();EP.shots[k][1](t);c.restore();c=o;return q}
world=function(t){NOW=t;let i=0;EP.shots.forEach((b,k)=>{if(t>=b[0])i=k});const ty=EP.shots[i][2],D={tail:.5,l:.24,u:.26,zoom:.2,iris:.34,cut:0}[ty]||0,u=i&&D?(t-EP.shots[i][0])/D:1;const B=shot(i,t,1);if(u>=1){c.drawImage(B,0,0);return}
 if(ty=='zoom'){const s=1.4-.4*eo(u);c.drawImage(B,540-540*s,900-900*s,W*s,H*s);c.globalAlpha=1-u;c.fillStyle='#fff';c.fillRect(0,0,W,H);c.globalAlpha=1;return}
 const A=shot(i-1,t,0);
 if(ty=='l'||ty=='u'){const N=12;for(let j=0;j<N;j++){const k=io(cl(u+j/N*.034/D*1.3)),d=ty=='l'?[W,0]:[0,H];c.globalAlpha=1/(j+1);c.drawImage(A,-d[0]*k,-d[1]*k);c.drawImage(B,d[0]*(1-k),d[1]*(1-k))}c.globalAlpha=1;return}
 if(ty=='iris'){const k=io(u);c.drawImage(A,0,0);c.save();c.beginPath();c.arc(540,960,1150*k,0,7);c.clip();c.drawImage(B,0,0);c.restore();c.beginPath();c.arc(540,960,1150*k,0,7);sh(null,26,'#fff');return}
 /* tail: the Fox's tail, solid and lit, sweeps the scene away */
 const X=lerp(-1100,W+1100,u);c.drawImage(A,0,0);if(X>0){c.save();c.beginPath();c.rect(0,0,Math.min(W,X),H);c.clip();c.drawImage(B,0,0);c.restore()}
 cam(540,960,1,()=>{const g=get('wipe',()=>{const q=grp(mesh(TAILG(),tailMat()));return q});g.position.set(X3(X)-5.5,Y3(960)-13,3);g.scale.set(9,9,5);g.rotation.set(0,0,.35-u*.5)},{still:true,pitch:0,floor:false,shadow:22})};
moving=()=>false;
const init0=init;init=function(j){init3();init0(j)};
/* ---------- overlay cards: clean white, soft shadow ---------- */
glow=function(col,b){c.shadowColor=b?'rgba(30,10,60,.35)':'transparent';c.shadowBlur=b?Math.min(26,b):0;c.shadowOffsetY=b?10:0};noglow=function(){c.shadowColor='transparent';c.shadowBlur=0;c.shadowOffsetY=0};
