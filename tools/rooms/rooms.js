// ---------- furnished units: modelled, furnished and lit in Blender (Cycles), with the light baked into the textures ----------
// Furniture follows the floor plans on greynew.capital/main-street, rooms the Phoenix Amdt 14 CAD. Files in rooms/, made by tools/rooms/.
// Units share rooms: x runs from the living room's outside wall to the bedrooms (mir: bedrooms on the left), dx shifts a room along x,
// fb turns the bathroom front to back, w moves a window up or down ([x0,x1,sill,head,move] on the front wall).
const FURN=(()=>{ const lk=k=>['lk_shell','lk_floor','lk_kit','lk_furn'].map(p=>({f:k+'_'+p}));
  const U1B1='unit1_b1_furn', SB1='s10_b1_furn', B2='unit1_b2_shell';
  const beds=(n,o)=>{ const d=o.dx||0, e=o.narrow?-.154:0; return [
    {f:o.b1}, {f:o.b1f,t:o.c1==='navy'?o.b1f:o.b1f+'_'+o.c1,dx:e}, {f:o.b2,w:o.h2?[[4.695,7.395,o.b2h-.45,o.b2h,o.h2-o.b2h]]:null}, {f:'unit1_b2_furn',t:o.c2==='sage'?'unit1_b2_furn':'unit1_b2_furn_'+o.c2,dx:e}, {f:o.bath||'unit1_bath',fb:!o.bath&&!o.nofb} ]; };
  const mk=(k,o)=>({mir:!!o.mir,dx:o.dx||0,narrow:!!o.narrow,k,nofb:!!o.nofb,parts:[...lk(k).map(p=>p.f.endsWith('shell')&&o.lw?{...p,w:o.lw}:p),...beds(k,o)]});
  const N={b1:'n2_b1_shell',b1f:U1B1,b2:B2,b2h:2.25}, S={b1:'s10_b1_shell',b1f:SB1,b2:B2,b2h:2.25}, P=.032;
  const S18=d=>[[1.71,3.51,.6,2.4,d]];
  return {
    1:mk('unit1',{b1:'unit1_b1_shell',b1f:U1B1,c1:'navy',b2:B2,b2h:2.25,h2:2.25,c2:'sage',nofb:true}),
    2:mk('n2',{...N,dx:P,h2:2.1,c1:'sage',c2:'coral'}),
    3:mk('n3',{...N,dx:P,mir:true,b1:'unit1_b1_shell',b2:'n3_b2_shell',b2h:2.4,h2:2.42,c1:'cream',c2:'navy'}),
    4:mk('n2',{...N,dx:P,narrow:true,b1:'n4_b1_shell',b2:'n4_b2_shell',bath:'n4_bath',c1:'navy',c2:'sage'}),
    5:mk('n2',{...N,dx:P,mir:true,narrow:true,b1:'n4_b1_shell',b2:'n4_b2_shell',bath:'n4_bath',c1:'coral',c2:'navy'}),
    6:mk('n2',{...N,dx:P,h2:2.4,c1:'sage',c2:'coral'}),
    7:mk('n2',{...N,dx:P,h2:2.4,c1:'cream',c2:'navy'}),
    8:mk('n8',{...N,mir:true,h2:2.4,c1:'navy',c2:'sage'}),
    9:mk('s9',{...S,h2:2.25,c1:'coral',c2:'navy',nofb:true}),
    10:mk('s10',{...S,dx:P,h2:2.1,c1:'sage',c2:'coral'}),
    11:mk('s10',{...S,dx:P,mir:true,h2:2.47,lw:S18(.07),c1:'cream',c2:'navy'}),
    12:mk('s10',{...S,dx:P,narrow:true,b1:'s12_b1_shell',b2:'s12_b2_shell',bath:'n4_bath',c1:'navy',c2:'sage'}),
    13:mk('s13',{...S,h2:2.4,c1:'coral',c2:'navy'}),
    14:mk('s10',{...S,dx:P,h2:2.4,c1:'sage',c2:'coral'}),
    15:mk('s10',{...S,dx:P,mir:true,h2:2.45,lw:S18(.05),c1:'cream',c2:'navy'}),
    16:mk('s16',{...S,mir:true,h2:2.4,c1:'navy',c2:'sage'}) }; })();
const READY=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16];   // units whose rooms are published
// where you stand and look when you step in, and the furniture you walk around: [x0,x1,y0,y1], metres, before dx
const ENTER={unit1:[1.3,.8,3.0,4.3],s9:[1.3,.8,3.0,4.3],n2:[3.7,.75,1.9,5.2],n8:[3.7,.75,1.9,5.2],n3:[.62,.75,2.5,5.2],s10:[.62,.75,2.9,4.6],s13:[3.7,.75,1.7,4.6],s16:[3.7,.75,1.7,4.6]};
const BLOCKS={ unit1:[[3.3,4.19,.3,2.06],[.95,2.21,3.1,3.88],[.24,3.09,5.01,5.81],[.24,3.09,6.6,7.26]],
  n2:[[.09,.98,4.93,6.69],[.95,2.21,3.48,4.25],[.09,2.94,1.69,2.49],[.09,2.94,.24,.9]], n3:[[.09,.98,4.93,6.69],[1.4,2.66,3.48,4.25],[1.34,4.19,1.69,2.49],[1.34,4.19,.24,.9]], n8:[[.24,1.13,4.93,6.69],[.95,2.21,3.48,4.25],[.24,3.09,1.69,2.49],[.24,3.09,.24,.9]],
  s10:[[3.3,4.19,.3,2.06],[.86,2.12,3.1,3.88],[.09,.71,4.87,7.26],[.09,2.94,6.6,7.26],[1.55,2.95,4.95,5.67]], s9:[[3.3,4.19,.3,2.06],[.95,2.21,3.1,3.88],[.24,.86,4.87,7.26],[.24,3.09,6.6,7.26],[1.7,3.1,4.95,5.67]],
  s13:[[.24,1.13,.3,2.06],[.95,2.21,3.1,3.88],[.24,.86,4.87,7.26],[.24,3.09,6.6,7.26],[1.7,3.1,4.95,5.67]] }; BLOCKS.s16=BLOCKS.s13;
const PHONE=matchMedia('(pointer:coarse)').matches, FILES=new Map();   // files in use, shared between units, with a count of the units using each
const hold=(k,make,drop)=>{ let e=FILES.get(k); if(!e) FILES.set(k,e={n:0,p:make(),drop}); e.n++; return e.p; };
const letGo=k=>{ const e=FILES.get(k); if(e&&!--e.n){ FILES.delete(k); e.p.then(e.drop,()=>{}); } };
async function roomGeo(f){
  const res=await fetch(`rooms/${f}.bin.gz`); if(!res.ok) throw new Error(res.status+' '+f);
  const buf=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), [nv,ni]=new Uint32Array(buf,0,2);
  const P=new Int16Array(buf,8,nv*3), off=8+nv*6+((4-(nv*6)%4)%4), T=new Uint16Array(buf,off,nv*2), I=new Uint32Array(buf,off+nv*4,ni);
  const pos=new Float32Array(nv*3); for(let i=0;i<nv;i++){ pos[i*3]=P[i*3]/3000; pos[i*3+1]=P[i*3+2]/3000; pos[i*3+2]=-P[i*3+1]/3000; }
  const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(pos,3)); geo.setAttribute('uv',new THREE.BufferAttribute(T,2,true)); geo.setIndex(new THREE.BufferAttribute(I,1)); return geo; }
async function roomTex(t){
  let tex=await new THREE.TextureLoader().loadAsync(`rooms/${t}.webp`);
  if(PHONE){ const c=document.createElement('canvas'); c.width=c.height=1024; c.getContext('2d').drawImage(tex.image,0,0,1024,1024); tex.dispose(); tex=new THREE.CanvasTexture(c); }   // phones: a quarter of the memory
  tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8;
  return new THREE.MeshBasicMaterial({map:tex,toneMapped:false,fog:false,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}); }
function moveWindows(geo,w){ const g=new THREE.BufferGeometry(), P=geo.attributes.position.clone(); g.setIndex(geo.index); g.setAttribute('uv',geo.attributes.uv); g.setAttribute('position',P);
  for(let i=0;i<P.count;i++){ const x=P.getX(i), z=P.getY(i), y=-P.getZ(i); if(y<.275) for(const [a,b,c,d,m] of w) if(x>a-.075&&x<b+.075&&z>c-.08&&z<d+.06) P.setY(i,z+m); }
  return g; }
const ROOMS={}, solid={};   // unit -> {ready:promise, group}
const inUnit=(u,mir)=>(x,y,z)=>toW(mir?u.x1-x*1000:u.x0+x*1000,u.front+u.side*y*1000,u.ffl+z);
function loadUnit(n){ return ROOMS[n]??=(()=>{ const e={}, u=unitByN[n], c=FURN[n]; e.keys=[]; e.seen=performance.now();
  const get=(k,make,drop)=>{ e.keys.push(k); return hold(k,make,drop); };
  e.ready=(async()=>{ const g=new THREE.Group(); g.position.copy(toW(c.mir?u.x1:u.x0,u.front,u.ffl+.003)); g.scale.set(c.mir?-1:1,1,u.side);
    const got=await Promise.all(c.parts.map(p=>Promise.all([get('g:'+p.f,()=>roomGeo(p.f),x=>x.dispose()),get('t:'+(p.t||p.f),()=>roomTex(p.t||p.f),m=>{ m.map.dispose(); m.dispose(); })])));
    for(let i=0;i<got.length;i++){ const p=c.parts[i], [geo,mat]=got[i], w=p.w&&p.w.filter(q=>Math.abs(q[4])>.001);
      if(!mat.userData.up){ mat.userData.up=true; renderer.initTexture(mat.map); await new Promise(r=>setTimeout(r,16)); }   // one texture a frame, so walking stays smooth
      const m=new THREE.Mesh(w&&w.length?moveWindows(geo,w):geo,mat); if(w&&w.length) (e.own??=[]).push(m.geometry); m.position.x=c.dx+(p.dx||0); if(p.fb){ m.scale.z=-1; m.position.z=-9.48; } g.add(m); }
    if(e.gone) return null;
    const gl=new THREE.Mesh(SHOWER.geo,SHOWER.mat); gl.position.set(6.93+c.dx+(c.narrow?-.154:0),1.0,c.nofb?-4.285:-5.195); g.add(gl);
    for(const y of [6.339,3.141]){ const b=new THREE.Mesh(JAMB.geo,JAMB.mat); b.position.set((c.narrow?7.676:7.83)-.0245+c.dx,1.06,-y); g.add(b); }   // the end of each robe opening
    root.add(g); g.updateMatrixWorld(true); e.group=g; for(const m of OLD[n]) m.visible=false; for(const m of GLASSOF[n].dark) m.visible=false; for(const m of GLASSOF[n].clear) m.visible=true;
    if(!solid[n]){ solid[n]=true; const xe=c.narrow?7.676:7.83, W=inUnit(u,c.mir), Q=(a,b)=>c.nofb?[a,b]:[9.48-b,9.48-a];
      for(const [a,b,y0,y1] of [...BLOCKS[c.k],[5.6+xe-7.83,xe,7.16,8.72],[5.6+xe-7.83,xe,.72,2.28],[4.26,5.88,...Q(3.77,4.37)],[5.29,6.6,...Q(5.24,5.71)]]){
        const m=new THREE.Mesh(new THREE.BoxGeometry(b-a,2.4,y1-y0)); m.visible=false; m.position.copy(W((a+b)/2+c.dx,(y0+y1)/2,1.2)); root.add(m); m.updateMatrixWorld(true); COLLIDE.push(m); } }
    return g; })().catch(x=>{ console.warn('furnished rooms not loaded',n,x); e.failed=true; });
  return e; })(); }
const JAMB={geo:new THREE.BoxGeometry(.05,2.12,.08),mat:new THREE.MeshBasicMaterial({color:'#cfccc6',toneMapped:false,fog:false})};
const SHOWER={geo:new THREE.BoxGeometry(.008,1.97,.99),mat:new THREE.MeshPhysicalMaterial({color:'#dfeeee',transparent:true,opacity:.16,roughness:.03,depthWrite:false})};
function dropUnit(n){ const e=ROOMS[n]; if(!e) return; delete ROOMS[n]; e.gone=true;
  e.ready.then(()=>{ if(e.group){ root.remove(e.group); if(!ROOMS[n]||!ROOMS[n].group){ for(const m of OLD[n]) m.visible=true; for(const m of GLASSOF[n].dark) m.visible=true; for(const m of GLASSOF[n].clear) m.visible=false; } } for(const g of e.own||[]) g.dispose(); e.keys.forEach(letGo); }); }
// "Step inside": puts you just inside the chosen unit's front door once its rooms are in; from anywhere inside it takes you back out
const insideBox=document.getElementById('inside'), insideBtn=document.getElementById('insideBtn'), insideSel=document.getElementById('insideSel'); let insideOf=0, entering=0;
for(const n of READY) insideSel.add(new Option('Unit '+n,n));
async function stepInto(n){ entering=n; insideBtn.disabled=insideSel.disabled=true; insideBtn.textContent='Opening the door…'; await loadUnit(n).ready; insideBtn.disabled=insideSel.disabled=false; entering=0;
  const u=unitByN[n], c=FURN[n], W=inUnit(u,c.mir), [x,y,a,b]=ENTER[c.k]; userMoved(); camera.fov=62; camera.updateProjectionMatrix(); camera.position.copy(W(x+c.dx,y,1.6)); setLook(W(a+c.dx,b,1.05)); window.__teleport=true; insideOf=-1; }
function stepOut(n){ const u=unitByN[n], c=FURN[n]; if(c.nofb) return goTo('street');   // units 1 and 9 open towards Main Street; the rest onto the driveway
  const W=inUnit(u,c.mir), x=ENTER[c.k][0]+c.dx; userMoved(); camera.position.copy(W(x,-6.5,1.75)); setLook(W(x,1,1.45)); window.__teleport=true; }
insideBtn.addEventListener('click',()=>{ insideOf>0 ? stepOut(insideOf) : stepInto(+insideSel.value); });
insideSel.addEventListener('change',()=>stepInto(+insideSel.value));
{ const n=+new URLSearchParams(location.search).get('unit'); if(READY.includes(n)) setTimeout(()=>{ insideSel.value=n; stepInto(n); },300); }   // ?unit=7 opens the model inside unit 7
const MIDDLE=M.units.map(u=>({n:u.n,x:(u.x0+u.x1)/2,y:u.front+u.side*5000,z:u.ffl}));
function roomStep(){ const X=camera.position.x*1000, Y=-camera.position.z*1000, inside=floorAt(X,Y)!==null; for(const l of LABELS) l.visible=!inside;
  const f=camera.fov+((inside?62:42)-camera.fov)*.08; if(Math.abs(f-camera.fov)>.01){ camera.fov=f; camera.updateProjectionMatrix(); }   // wider view in rooms
  const near=MIDDLE.map(m=>({n:m.n,d:Math.hypot(X-m.x,Y-m.y,(camera.position.y+DATUM-m.z-1.6)*1500)})).sort((a,b)=>a.d-b.d);
  const now=inside?near.find(q=>{ const u=unitByN[q.n]; return X>=u.x0&&X<=u.x1&&(Y-u.front)*u.side>0; })?.n||near[0].n:0;
  if(now!==insideOf&&!entering){ insideOf=now; insideBtn.textContent=now?'Back outside':'Step inside'; if(now&&READY.includes(now)) insideSel.value=now; }
  insideBox.hidden=restore.hidden;
  // keep the rooms of the nearest units only: 3 on a computer, 2 on a phone
  const max=PHONE?2:3, want=near.filter(q=>READY.includes(q.n)&&q.d<(ROOMS[q.n]?21000:15000)).slice(0,max).map(q=>q.n);
  if(anim) return; if(entering&&!want.includes(entering)) want.splice(max-1,9,entering);
  if(now&&READY.includes(now)&&!want.includes(now)) want.splice(max-1,9,now);
  for(const n of Object.keys(ROOMS)) if(!want.includes(+n)) dropUnit(+n);
  for(const n of want) if(!ROOMS[n]) loadUnit(n); }
