import json,os
p='/home/claude/main-street-model/index.html'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# ---- 1. window heights to the Phoenix Amdt 14 elevation DWGs (head height above each unit's floor)
i=s.index('const M = ')+10; M,n=json.JSONDecoder().raw_decode(s[i:]); U={u['n']:u for u in M['units']}; ch=0
HEAD={1:2250,2:2100,3:2420,4:2400,5:2400,6:2400,7:2400,8:2400,9:2250,11:2470,12:2400,13:2400,14:2400,15:2450,16:2400}
for o in M['openings']:
    us=[u for u in M['units'] if u['blk']==o['blk']]; f=o['face']
    if f=='F':
        u=next(u for u in us if u['lx0']<=o['lx']<=u['lx1']); h=HEAD.get(u['n']) or (2100 if o['code']=='S4527' else 2400)
    elif f=='W' and o['blk'] in 'AC': h=2250
    elif f=='W': h=2100 if (o['blk']=='B' and o['ly']>8000) else 2400
    elif f=='E': h={'A':2100 if o['ly']>8000 else 2400,'B':2100,'C':2400,'D':2400}[o['blk']]
    else: continue
    if o['sill']!=h-o['h']: ch+=1; o['sill']=h-o['h']
print('windows changed',ch); s=s[:i]+json.dumps(M,separators=(',',':'))+s[i+n:]
r("||M.units.find(v=>v.blk===o.blk);\n  // parapet-panel windows share one level (elevation DWG): sill 2100 (A/C) / 2400 (B/D) above the higher unit's FFL","||M.units.filter(v=>v.blk===o.blk).pop();   // past the east end wall: the last unit\n  // o.sill is set from the head heights on the Amdt 14 elevation DWGs, above the unit's own FFL")
r("  const feat0=M.features.find(f=>f.blk===o.blk); const inPanel = o.face==='F' && o.X>feat0.X0 && o.X<feat0.X1;\n","")
r("const ffl = inPanel ? unitByN[M.blocks[o.blk].units[1]].ffl : u.ffl;","const ffl = u.ffl;")
r("const sill = inPanel ? ((o.blk==='A'||o.blk==='C')?2100:2400) : o.sill;","const sill = o.sill;")
r("const head=hu.ffl+(((f.blk==='A'||f.blk==='C')?2100:2400)+pw[0].h)/1000;","const p0=pw.reduce((a,b)=>a.X<b.X?a:b), head=hu.ffl+(p0.sill+p0.h)/1000;")
r("hood band 265 above the window heads","hood band 320 above the window heads"); r("head+0.265, head+0.465","head+0.32, head+0.52")
# ---- 2. unit 1 is furnished: real window openings, its plain interior is only a stand-in until the rooms load
r("function box(X0,X1,Y0,Y1,z0,z1,mat,opt={}){","""// real openings through unit 1's outside walls (furnished unit): [X0,X1,Y0,Y1,z0,z1]; every wall box is split around them
const HOLES=[]; { const u=M.units[0], h=(a,b,c,d,e,f)=>HOLES.push([u.x0+a,u.x0+b,u.front+c,u.front+d,u.ffl+e,u.ffl+f]);
  h(5295,6795,9600,9910,0.9,2.1); h(4100,4265,7900,9410,1.5,2.1); h(1005,3705,-45,240,1.8,2.25); h(4695,7395,-45,240,1.8,2.25); h(-65,240,2185,3985,0.75,2.25); h(-65,240,5995,6595,0.75,2.25); }
const U1OLD=[];   // unit 1's plain walls, floors and ceiling: hidden once the furnished rooms are in (they still stop you walking through walls)
function box(X0,X1,Y0,Y1,z0,z1,mat,opt={}){
  { const x0=Math.min(X0,X1),x1=Math.max(X0,X1),y0=Math.min(Y0,Y1),y1=Math.max(Y0,Y1);
    if(!opt.whole) for(const h of HOLES) if(x0<h[1]-1&&x1>h[0]+1&&y0<h[3]-1&&y1>h[2]+1&&z0<h[5]-.001&&z1>h[4]+.001){
      const thinX=h[1]-h[0]<h[3]-h[2]; let m=null; const put=(a,b,c,d,e,f)=>{ if(b-a>1&&d-c>1&&f-e>.001) m=box(a,b,c,d,e,f,mat,opt)||m; };
      if(thinX){ put(x0,x1,y0,h[2],z0,z1); put(x0,x1,h[3],y1,z0,z1); const c=Math.max(y0,h[2]), d=Math.min(y1,h[3]); put(x0,x1,c,d,z0,Math.min(z1,h[4])); put(x0,x1,c,d,Math.max(z0,h[5]),z1); }
      else { put(x0,h[0],y0,y1,z0,z1); put(h[1],x1,y0,y1,z0,z1); const a=Math.max(x0,h[0]), b=Math.min(x1,h[1]); put(a,b,y0,y1,z0,Math.min(z1,h[4])); put(a,b,y0,y1,Math.max(z0,h[5]),z1); }
      return m; } }""")
r('sh.lineTo(a0/1000, zAt(a0+2)-DATUM); sh.closePath();','''sh.lineTo(a0/1000, zAt(a0+2)-DATUM); sh.closePath();
  if(axis==='Y') for(const h of HOLES) if(h[2]>=Math.min(a0,a1)&&h[3]<=Math.max(a0,a1)&&h[0]<Math.max(fixed0,fixed1)&&h[1]>Math.min(fixed0,fixed1)){ const a=h[2]/1000,b=h[3]/1000,c=h[4]-DATUM,d=h[5]-DATUM;
    sh.holes.push(new THREE.Path([new THREE.Vector2(a,c),new THREE.Vector2(b,c),new THREE.Vector2(b,d),new THREE.Vector2(a,d)])); }''')
r("  segs.forEach(([a,b,d])=>box(x0+(a-u.lx0)+60","  const old0=root.children.length;\n  segs.forEach(([a,b,d])=>box(x0+(a-u.lx0)+60")
i=s.index("  const rsegs=[];"); s=s[:i]+"  if(u.n===1) U1OLD.push(...root.children.slice(old0).filter(m=>m.material===CEILM));\n"+s[i:]
r("Math.max(...us.map(u=>u.fc))-0.06, PLASTER, true); }","Math.max(...us.map(u=>u.fc))-0.06, PLASTER, true); if(blk==='A'&&Math.max(...r[0].map(p=>p[0]))<7951) U1OLD.push(root.children[root.children.length-1]); }")
r("extrude(shapeOf(r,blk), ffl, ffl+0.012, FLOORMAT[f.c], false); } }","{ const m=extrude(shapeOf(r,blk), ffl, ffl+0.012, FLOORMAT[f.c], false); if(blk==='A'&&Math.max(...r[0].map(p=>p[0]))<7951) U1OLD.push(m); } } }")
r("ffl+DOOR_HEAD,u.fc-0.06,PLASTERD);","ffl+DOOR_HEAD,u.fc-0.06,PLASTERD); if(u.n===1) U1OLD.push(root.children[root.children.length-1]);")
# ---- 3. see-through glass, labels
r("const SGDI={}, WINI={};","const SGDI={}, WINI={}, WINC={};   // WINC: windows of the furnished unit, with see-through glass")
r("    (WINI[o.code]??=[]).push(","    (u.n===1&&o.blk==='A' ? WINC : WINI)[o.code]??=[]; (u.n===1&&o.blk==='A' ? WINC : WINI)[o.code].push(")
r('''s.renderOrder=5; return s;''','''s.renderOrder=5; LABELS.push(s); return s;''')
r('''const DOORSET=[];''','''const LABELS=[];   // signs float over everything, so they are hidden while you are inside a unit
const DOORSET=[];''')
r('''  compassStep();
''','''  compassStep(); roomStep();
''')
r("if(sg&&sg.index.count) instanced(sg,scr,WINI[k]); } }","""if(sg&&sg.index.count) instanced(sg,scr,WINI[k]); }
  const clear=new THREE.MeshPhysicalMaterial({color:'#39444b',transparent:true,opacity:.07,roughness:.02,metalness:0,envMapIntensity:.8,side:THREE.DoubleSide,depthWrite:false});
  const scc=new THREE.MeshStandardMaterial({color:'#1e1f1d',transparent:true,opacity:.18,roughness:1,depthWrite:false});
  for(const k in WINC){ instanced(PARTS['win_'+k+'_frame'],PARTMAT,WINC[k]); instanced(PARTS['win_'+k+'_glass'],clear,WINC[k]); const sg=PARTS['win_'+k+'_screen']; if(sg&&sg.index.count) instanced(sg,scc,WINC[k]); } }
// ---------- furnished unit 1: modelled, furnished and lit in Blender (Cycles), with the light baked into the textures ----------
// furniture follows the floor plans on greynew.capital/main-street. rooms/unit1_*.bin.gz + .webp, fetched when you come near the unit.
const ROOM_PARTS=['lk_shell','lk_floor','lk_kit','lk_furn','bath','b2_shell','b2_furn','b1_shell','b1_furn'];
async function roomPart(name){
  const res=await fetch(`rooms/unit1_${name}.bin.gz`); if(!res.ok) throw new Error(res.status+' '+name);
  const buf=await new Response(res.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), [nv,ni]=new Uint32Array(buf,0,2);
  const P=new Int16Array(buf,8,nv*3), off=8+nv*6+((4-(nv*6)%4)%4), T=new Uint16Array(buf,off,nv*2), I=new Uint32Array(buf,off+nv*4,ni);
  const pos=new Float32Array(nv*3); for(let i=0;i<nv;i++){ pos[i*3]=P[i*3]/3000; pos[i*3+1]=P[i*3+2]/3000; pos[i*3+2]=-P[i*3+1]/3000; }
  const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(pos,3)); geo.setAttribute('uv',new THREE.BufferAttribute(T,2,true)); geo.setIndex(new THREE.BufferAttribute(I,1));
  let tex=await new THREE.TextureLoader().loadAsync(`rooms/unit1_${name}.webp`);
  if(matchMedia('(pointer:coarse)').matches){ const c=document.createElement('canvas'); c.width=c.height=1024; c.getContext('2d').drawImage(tex.image,0,0,1024,1024); tex.dispose(); tex=new THREE.CanvasTexture(c); }   // phones: a quarter of the memory
  tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8;
  return new THREE.Mesh(geo,new THREE.MeshBasicMaterial({map:tex,toneMapped:false,fog:false,side:THREE.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1})); }
let ROOMS=null;
function loadRooms(){ return ROOMS??=(async()=>{ const u=unitByN[1], g=new THREE.Group(); g.position.copy(toW(u.x0,u.front,u.ffl+0.003));
    for(const m of await Promise.all(ROOM_PARTS.map(roomPart))) g.add(m);
    const gl=new THREE.Mesh(new THREE.BoxGeometry(0.008,1.97,0.99),new THREE.MeshPhysicalMaterial({color:'#dfeeee',transparent:true,opacity:.16,roughness:.03,depthWrite:false})); gl.position.set(6.93,1.0,-4.285); g.add(gl);   // shower screen
    root.add(g); for(const m of U1OLD) m.visible=false;
    // furniture you walk around, not through: [x0,x1,y0,y1] in metres from the unit's corner
    for(const [a,b,c,d] of [[5.6,7.83,7.16,8.72],[5.6,7.83,0.72,2.28],[3.3,4.19,0.3,2.06],[0.95,2.21,3.1,3.88],[0.24,3.09,5.01,5.81],[0.24,3.09,6.6,7.26],[4.26,5.88,3.77,4.37],[5.29,6.6,5.24,5.71]]){
      const m=new THREE.Mesh(new THREE.BoxGeometry(b-a,2.4,d-c)); m.visible=false; m.position.set((a+b)/2,1.2,-(c+d)/2); g.add(m); m.updateMatrixWorld(true); COLLIDE.push(m); }
    g.updateMatrixWorld(true); return g; })().catch(e=>{ console.warn('furnished rooms not loaded',e); }); }
function roomStep(){ const X=camera.position.x*1000, Y=-camera.position.z*1000, inside=floorAt(X,Y)!==null; for(const l of LABELS) l.visible=!inside;
  if(!ROOMS && Math.hypot(X+27000,Y-14000)<26000) loadRooms(); }""")
open(p,'w').write(s)
h=open('north.py').read(); hook=h[h.index("hook='''")+8:]; hook=hook[:hook.index("'''")]
hook=hook.replace("fr_();window.__ready=1;\n","",1)+"\nconst v0=window.__v; window.__v=(...a)=>{ camera.near=.05;camera.updateProjectionMatrix(); v0(...a); if(a[8]){camera.fov=a[8];camera.updateProjectionMatrix();} for(let k=0;k<(a[9]?0:40);k++){window.__teleport=true;walkStep();} roomStep(); fr_(); return LABELS[0].visible;};window.__walk=(path)=>{ const u=unitByN[1], W=([x,y])=>toW(u.x0+x*1000,u.front+y*1000,u.ffl+1.6), out=[]; camera.position.copy(W(path[0])); lastSafe.copy(camera.position); for(let i=0;i<60;i++){window.__teleport=true;walkStep();} for(const q of path.slice(1)){ const T=W(q); for(let i=0;i<400;i++){ const d=T.clone().sub(camera.position); d.y=0; if(d.length()<.06) break; camera.position.add(d.setLength(Math.min(.05,d.length()))); walkStep(); } const e=T.clone().sub(camera.position); e.y=0; out.push(q.join(',')+':'+(e.length()<.35?'ok':'STUCK '+e.length().toFixed(2))); } return out; };window.__ready=0;loadRooms().then(()=>{fr_();window.__ready=1;});\n"
j=s.rindex('</script>'); t=s[:j]+hook+s[j:]
open('t/newt.html','w').write(t.replace('new THREE.WebGLRenderer({','new THREE.WebGLRenderer({preserveDrawingBuffer:true,',1))
