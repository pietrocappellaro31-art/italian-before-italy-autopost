// 3D objects for the sponsored Stories. Lengths are in scene units: the visible stage is about 7 wide and 6 high.
import * as T from 'three';
import {RoundedBoxGeometry as RB} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const mat=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.5,...o});
const mesh=(g,m,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;return o};
const box=(w,h,d,r,m,x,y,z)=>mesh(new RB(w,h,d,6,r),m,x,y,z);
const cyl=(a,b,h,m,x,y,z)=>mesh(new T.CylinderGeometry(a,b,h,64),m,x,y,z);
const group=(...k)=>{const g=new T.Group();g.add(...k);return g};
const gold=()=>mat('#e8b23a',{metalness:.85,roughness:.28});
const tex=async u=>{const t=await new T.TextureLoader().loadAsync(u);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;return t};
const face=(t,w,h,x,y,z)=>{const m=mesh(new T.PlaneGeometry(w,h),new T.MeshPhysicalMaterial({map:t,roughness:.45,clearcoat:.35,clearcoatRoughness:.3}),x,y,z);m.castShadow=false;return m};
function canvasTex(w,h,f){const k=document.createElement('canvas');k.width=w;k.height=h;f(k.getContext('2d'),w,h);const t=new T.CanvasTexture(k);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;return t}
function rr(w,h,r,tail){const s=new T.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);
  if(tail<0){s.lineTo(x+r+.05,y);s.lineTo(x+r-.12,y-.42);s.lineTo(x+r+.55,y)}
  if(tail>0){s.lineTo(x+w-r-.55,y);s.lineTo(x+w-r+.12,y-.42);s.lineTo(x+w-r-.05,y)}
  s.lineTo(x+w-r,y);s.quadraticCurveTo(x+w,y,x+w,y+r);s.lineTo(x+w,y+h-r);s.quadraticCurveTo(x+w,y+h,x+w-r,y+h);s.lineTo(x+r,y+h);s.quadraticCurveTo(x,y+h,x,y+h-r);s.lineTo(x,y+r);s.quadraticCurveTo(x,y,x+r,y);return s}
const OBJ={
  async book({img,w=2.9,h=4.35,d=.42,spine='#fff'}){const p=mat('#fbf6ea',{roughness:.9}),c=mat(spine);
    const lines=canvasTex(64,512,(x,W,H)=>{x.fillStyle='#f6efdf';x.fillRect(0,0,W,H);for(let i=0;i<W;i+=3){x.fillStyle=i%2?'#ddd2bb':'#ece2cd';x.fillRect(i,0,1,H)}});
    const pages=mesh(new T.BoxGeometry(w-.14,h-.16,d-.1),[new T.MeshStandardMaterial({map:lines,roughness:.9}),p,p,p,p,p],0,0,0);
    return group(pages,box(w,h,.05,.02,c,0,0,d/2-.02),box(w,h,.05,.02,c,0,0,-d/2+.02),box(.07,h,d,.03,c,-w/2+.03,0,0),face(await tex(img),w-.01,h-.01,0,0,d/2+.0075))},
  // a speech bubble with real thickness: Italian on top, English under it
  async bubble({it,en,color='#fff',ink='#1b1035',tail=-1,w=3.6}){const h=en?1.2:.9,g=new T.ExtrudeGeometry(rr(w,h,.38,tail),{depth:.24,bevelEnabled:true,bevelSize:.06,bevelThickness:.06,bevelSegments:6,curveSegments:24});
    const S=300,t=canvasTex(w*S,h*S,(x,W,H)=>{x.textAlign='center';x.textBaseline='middle';x.fillStyle=ink;let s=118;do{x.font=`900 ${s}px Mont`;s-=2}while(x.measureText(it).width>W-110);x.fillText(it,W/2,en?H*.37:H/2);if(en){s=74;do{x.font=`700 ${s}px Mont`;s-=2}while(x.measureText(en).width>W-120);x.globalAlpha=.78;x.fillText(en,W/2,H*.71)}});
    const f=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:true,toneMapped:false}));f.position.z=.305;const b=mesh(g,mat(color,{roughness:.35,clearcoat:.6}));b.castShadow=b.receiveShadow=false;return group(b,f)},
  async laptop({img,body='#d9dde6'}){const m=mat(body,{metalness:.55,roughness:.32}),k=mat('#20243a');const t=await tex(img);
    const scr=group(box(4.7,3.1,.14,.07,m,0,1.55,0),box(4.54,2.94,.03,.01,k,0,1.55,.065),(()=>{const f=new T.Mesh(new T.PlaneGeometry(4.3,4.3*2/3-.0),new T.MeshBasicMaterial({map:t,toneMapped:false}));t.repeat.set(1,.95);t.offset.set(0,.03);f.scale.y=.95;f.position.set(0,1.55,.085);return f})());
    scr.rotation.x=-.2;scr.position.set(0,.1,-1.45);const keys=new T.Group();for(let r=0;r<4;r++)for(let i=0;i<12;i++)keys.add(box(.29,.05,.27,.02,k,-1.87+i*.34,.12,-.98+r*.33));
    return group(box(4.7,.18,3.1,.08,m,0,0,0),keys,box(1.5,.02,.85,.01,mat('#c3c8d4',{metalness:.5}),0,.095,.95),scr)},
  async suitcase({color='#ff5a36',trim='#5a2413'}){const m=mat(color,{roughness:.38,clearcoat:.5}),l=mat(trim,{roughness:.6}),g=group(box(3.5,2.5,1.15,.28,m,0,0,0));
    for(const x of[-.95,.95])g.add(box(.34,2.56,1.21,.12,l,x,0,0),box(.46,.34,.12,.04,gold(),x,.55,.61),box(.2,.14,.14,.03,l,x,.55,.63));
    for(const x of[-1.6,1.6])for(const y of[-1.1,1.1])g.add(mesh(new T.SphereGeometry(.28,32,24),l,x,y,.36));
    const a=new T.Mesh(new T.TorusGeometry(.52,.1,24,64,Math.PI),l);a.position.set(0,1.27,0);a.castShadow=true;g.add(a,cyl(.14,.14,.12,gold(),-.52,1.28,0),cyl(.14,.14,.12,gold(),.52,1.28,0));
    const st=(txt,c,x,y,r)=>{const f=new T.Mesh(new T.PlaneGeometry(1,.62),new T.MeshStandardMaterial({transparent:true,roughness:.6,map:canvasTex(500,310,(k,W,H)=>{k.fillStyle='#fff';k.beginPath();k.roundRect(8,8,W-16,H-16,60);k.fill();k.fillStyle=c;k.beginPath();k.roundRect(28,28,W-56,H-56,44);k.fill();k.fillStyle='#fff';k.font='900 92px Mont';k.textAlign='center';k.textBaseline='middle';k.fillText(txt,W/2,H/2+4)})}));f.position.set(x,y,.585);f.rotation.z=r;return f};
    g.add(st('ROMA','#1f6fe5',0,.22,.12),st('VENEZIA','#0f9d76',.02,-.62,-.1));return g},
  async envelope({color='#fff3da',seal='#d8233c'}){const m=mat(color,{roughness:.8}),g=group(box(4.2,2.8,.12,.05,m,0,0,0));
    const s=new T.Shape();s.moveTo(-2.05,1.36);s.lineTo(2.05,1.36);s.lineTo(.12,-.18);s.quadraticCurveTo(0,-.27,-.12,-.18);s.closePath();
    g.add(mesh(new T.ExtrudeGeometry(s,{depth:.03,bevelSize:.02,bevelThickness:.02}),mat('#ffe9c0',{roughness:.8}),0,0,.075));
    const c=cyl(.42,.46,.14,mat(seal,{roughness:.3,clearcoat:.8}),0,-.12,.17);c.rotation.x=Math.PI/2;g.add(c);
    const h=new T.Shape();h.moveTo(0,-.2);h.bezierCurveTo(-.34,.05,-.2,.3,0,.12);h.bezierCurveTo(.2,.3,.34,.05,0,-.2);g.add(mesh(new T.ExtrudeGeometry(h,{depth:.04,bevelSize:.015,bevelThickness:.015}),mat('#ff8a94'),0,-.14,.235));
    g.add(box(3.7,2.6,.03,.01,mat('#ffffff',{roughness:.9}),.05,.62,-.09));return g},
  async glasses(){const mk=(x,r)=>{const P=[[.0,0],[.62,.02],[.6,.07],[.09,.14],[.06,.3],[.06,1.45],[.16,1.6],[.4,2.0],[.47,2.7],[.42,3.5]].map(p=>new T.Vector2(...p)),I=[[0,1.72],[.34,2.03],[.425,2.7],[.41,3.02],[0,3.02]].map(p=>new T.Vector2(...p));
      const gl=mesh(new T.LatheGeometry(new T.SplineCurve(P).getPoints(90),80),new T.MeshPhysicalMaterial({color:'#fff',roughness:.02,transparent:true,opacity:.42,side:T.DoubleSide,clearcoat:1,envMapIntensity:2.2}));
      const wine=mesh(new T.LatheGeometry(I,80),new T.MeshPhysicalMaterial({color:'#ffc93c',roughness:.1,clearcoat:1,emissive:'#d98a00',emissiveIntensity:.35}));const g=group(gl,wine);
      for(let i=0;i<16;i++){const b=mesh(new T.SphereGeometry(.018+.018*((i*7)%3)/2,12,12),mat('#fff8d8',{emissive:'#fff2b0',emissiveIntensity:.5}),.3*Math.cos(i*2.4),2.0+i*.063,.33+.05*Math.sin(i));b.castShadow=false;g.add(b)}
      g.position.x=x;g.rotation.z=r;return g};return group(mk(-1.02,-.17),mk(1.02,.17))},
  async gift({color='#ff3d6e',ribbon='#ffd23f'}){const m=mat(color,{roughness:.35,clearcoat:.5}),r=mat(ribbon,{roughness:.3,clearcoat:.7});
    const loop=s=>{const c=new T.CatmullRomCurve3([[0,0,0],[.5*s,.62,.1],[1.15*s,.78,0],[1.2*s,.3,-.05],[.5*s,.05,0]].map(p=>new T.Vector3(...p)),true);const o=mesh(new T.TubeGeometry(c,100,.13,20,true),r);o.position.set(0,1.75,0);o.scale.z=1.9;return o};
    return group(box(3,2.3,3,.1,m,0,0,0),box(3.24,.62,3.24,.1,m,0,1.35,0),box(.6,2.32,3.05,.03,r,0,0,0),box(3.05,2.32,.6,.03,r,0,0,0),box(.62,.65,3.29,.05,r,0,1.355,0),box(3.29,.65,.62,.05,r,0,1.355,0),loop(1),loop(-1),mesh(new T.SphereGeometry(.27,32,24),r,0,1.85,0))},
  async cup({color='#fff'}){const m=mat(color,{roughness:.18,clearcoat:1}),P=[[0,0],[.42,0],[.5,.06],[.78,.5],[.88,1.0],[.82,1.0],[.72,.52],[.45,.12],[0,.1]].map(p=>new T.Vector2(...p));
    const h=mesh(new T.TorusGeometry(.28,.075,20,48),m,.98,.58,0);const S=[[0,0],[.7,0],[1.4,.16],[1.4,.21],[.7,.08],[0,.08]].map(p=>new T.Vector2(...p));
    const s=mesh(new T.LatheGeometry(S,80),m,0,-.1,0),f=cyl(.8,.77,.03,mat('#c98a4b',{roughness:.5}),0,.88,0);return group(mesh(new T.LatheGeometry(P,80),m),h,s,f)}
};
window.stage=async(spec,W,H)=>{
  await Promise.all(['900 40px Mont','700 40px Mont'].map(f=>document.fonts.load(f)));
  const r=new T.WebGLRenderer({canvas:document.getElementById('gl'),antialias:true,alpha:true,preserveDrawingBuffer:true});r.setSize(W,H,false);r.shadowMap.enabled=true;r.shadowMap.type=T.VSMShadowMap;r.toneMapping=T.NoToneMapping;
  const s=new T.Scene(),cam=new T.PerspectiveCamera(26,W/H,.1,100);cam.position.set(0,2.1,15.5);cam.lookAt(0,.15,0);
  s.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;s.environmentIntensity=.42;
  const k=new T.DirectionalLight('#fff4e2',2.1);k.position.set(-5,9,7);k.castShadow=true;k.shadow.mapSize.set(2048,2048);k.shadow.radius=9;k.shadow.blurSamples=25;k.shadow.bias=-.0004;Object.assign(k.shadow.camera,{left:-7,right:7,top:7,bottom:-7});s.add(k);
  const b=new T.DirectionalLight('#ffffff',.6);b.position.set(6,3,5);s.add(b);
  const fl=new T.Mesh(new T.PlaneGeometry(60,60),new T.ShadowMaterial({opacity:.3,color:spec.shadow||'#180a30'}));fl.rotation.x=-Math.PI/2;fl.position.y=spec.floor??-2.55;fl.receiveShadow=true;s.add(fl);
  for(const o of spec.objects){const g=await OBJ[o.kind](o);g.position.set(...(o.at||[0,0,0]));g.rotation.set(...(o.rot||[0,0,0]));g.scale.setScalar(o.scale||1);s.add(g)}
  r.render(s,cam);window.ready=true};
