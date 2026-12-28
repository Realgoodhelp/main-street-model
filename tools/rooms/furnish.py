import json,sys
p='/home/claude/main-street-model/index.html'; s=open(p).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
i=s.index('const INTERIOR=')+15; I,n=json.JSONDecoder().raw_decode(s[i:])
L=I['A']['lining']; keep=[w for w in L if w[0] not in ([[4261,9657],[4261,9670],[7829,9670],[7829,9657]],[[4183,7901],[4170,7901],[4170,9409],[4183,9409]])]
assert len(L)-len(keep)==2; I['A']['lining']=keep; s=s[:i]+json.dumps(I,separators=(',',':'))+s[i+n:]
r('function slopedWall(axis, a0,a1, fixed0,fixed1, zAt, zb, mat){','function slopedWall(axis, a0,a1, fixed0,fixed1, zAt, zb, mat, hole){   // hole: [a0,a1,z0,z1] window opening')
r('sh.lineTo(a0/1000, zAt(a0+2)-DATUM); sh.closePath();','''sh.lineTo(a0/1000, zAt(a0+2)-DATUM); sh.closePath();
  if(hole){ const [h0,h1,q0,q1]=hole, a=h0/1000,b=h1/1000,c=q0-DATUM,d=q1-DATUM; sh.holes.push(new THREE.Path([new THREE.Vector2(a,c),new THREE.Vector2(b,c),new THREE.Vector2(b,d),new THREE.Vector2(a,d)])); }''')
r('''const REAR_DOORS=''','''const FURNISHED={1:{bed1:{rear:[5295,6795,0.9,2.1], side:[7900,9410,1.5,2.1]}}};   // furnished rooms: real openings behind these windows
const REAR_DOORS=''')
r('''      boxDoorX(x0+(a-u.lx0),x0+(b-u.lx0),Y-s*WT,Y,zb,roofUnder(d)''','''      const fr=FURNISHED[u.n]?.bed1?.rear, X0=x0+(a-u.lx0), X1=x0+(b-u.lx0), m=sized(MAT.board(),b-a,4000);
      if(fr&&d===9900){ const h0=B.x0+fr[0], h1=B.x0+fr[1]; box(X0,h0,Y-s*WT,Y,zb,roofUnder(d),m); box(h1,X1,Y-s*WT,Y,zb,roofUnder(d),m); box(h0,h1,Y-s*WT,Y,zb,ffl+fr[2],m); box(h0,h1,Y-s*WT,Y,ffl+fr[3],roofUnder(d),m); }
      else boxDoorX(x0+(a-u.lx0),x0+(b-u.lx0),Y-s*WT,Y,zb,roofUnder(d)''')
r("Y=>roofUnder(Math.abs(Y-F)), zb, sized(MAT.board(),2400,4000)); }","Y=>roofUnder(Math.abs(Y-F)), zb, sized(MAT.board(),2400,4000), FURNISHED[u.n]?.bed1?.side && (h=>[F+s*h[0],F+s*h[1],ffl+h[2],ffl+h[3]])(FURNISHED[u.n].bed1.side)); }")
r("const SGDI={}, WINI={};","const SGDI={}, WINI={}, WINC={};   // WINC: windows of furnished rooms, with see-through glass")
r("    (WINI[o.code]??=[]).push(","    ((FURNISHED[u.n]?.bed1 && (o.face==='S'||o.face==='R') && o.code!=='SGD' ? WINC : WINI)[o.code]??=[]).push(")
r("if(sg&&sg.index.count) instanced(sg,scr,WINI[k]); } }","""if(sg&&sg.index.count) instanced(sg,scr,WINI[k]); }
  const clear=new THREE.MeshPhysicalMaterial({color:'#39444b',transparent:true,opacity:.07,roughness:.02,metalness:0,envMapIntensity:.8,side:THREE.DoubleSide,depthWrite:false});
  const scc=new THREE.MeshStandardMaterial({color:'#1e1f1d',transparent:true,opacity:.18,roughness:1,depthWrite:false});
  for(const k in WINC){ instanced(PARTS['win_'+k+'_frame'],PARTMAT,WINC[k]); const g=instanced(PARTS['win_'+k+'_glass'],clear,WINC[k]); const sg=PARTS['win_'+k+'_screen']; if(sg&&sg.index.count) instanced(sg,scc,WINC[k]); } }
// ---------- furnished rooms: modelled, furnished and lit in Blender (Cycles), with the light baked into the textures ----------
// each room is two meshes (shell, furniture) in rooms/, loaded after the page is up; furniture follows the floor plans on greynew.capital
async function loadRoom(name, u, lx, ly){
  const g=new THREE.Group(); g.position.copy(toW(u.x0+lx+3,u.front+u.side*(ly+3),u.ffl+0.016)); g.scale.set(.9983,.9944,.9982);
  await Promise.all(['shell','furn'].map(async part=>{
    const buf=await (await fetch(`rooms/${name}_${part}.bin`)).arrayBuffer(); const [nv,ni]=new Uint32Array(buf,0,2);
    const P=new Int16Array(buf,8,nv*3), off=8+nv*6+((4-(nv*6)%4)%4), T=new Uint16Array(buf,off,nv*2), I=new Uint32Array(buf,off+nv*4,ni);
    const pos=new Float32Array(nv*3); for(let i=0;i<nv;i++){ pos[i*3]=P[i*3]/4000; pos[i*3+1]=P[i*3+2]/4000; pos[i*3+2]=-P[i*3+1]/4000; }
    const geo=new THREE.BufferGeometry(); geo.setAttribute('position',new THREE.BufferAttribute(pos,3)); geo.setAttribute('uv',new THREE.BufferAttribute(T,2,true)); geo.setIndex(new THREE.BufferAttribute(I,1));
    const tex=await new THREE.TextureLoader().loadAsync(`rooms/${name}_${part}.jpg`); tex.colorSpace=THREE.SRGBColorSpace; tex.anisotropy=8;
    g.add(new THREE.Mesh(geo,new THREE.MeshBasicMaterial({map:tex,toneMapped:false,fog:false,side:THREE.DoubleSide}))); }));
  root.add(g); return g; }
{ const u=unitByN[1], X=u.x0; box(X+4190,X+4259,u.front+6450,u.front+7322,u.ffl+2.04,u.fc-0.06,PLASTERD); }   // wall over the bedroom doorway
const ROOMS=loadRoom('unit1_bed1',unitByN[1],4260,6380).catch(e=>console.warn('room not loaded',e));""")
r('''s.renderOrder=5; return s;''','''s.renderOrder=5; LABELS.push(s); return s;''')
r('''const DOORSET=[];''','''const LABELS=[];   // street names float over everything, so they are hidden while you are inside a unit
const DOORSET=[];''')
r('''  compassStep();
''','''  compassStep();
  { const inside=floorAt(camera.position.x*1000,-camera.position.z*1000)!==null; for(const l of LABELS) if(l.userData.street!==false) l.visible=!inside; }
''')
open(p,'w').write(s)
h=open('north.py').read(); hook=h[h.index("hook='''")+8:]; hook=hook[:hook.index("'''")]
hook+="\nconst v0=window.__v; window.__v=(...a)=>{ camera.near=.05;camera.updateProjectionMatrix(); v0(...a); if(a[8]){camera.fov=a[8];camera.updateProjectionMatrix();} for(let k=0;k<40;k++){window.__teleport=true;walkStep();} fr_(); return camera.fov;};window.__ready=0;ROOMS.then(()=>{fr_();window.__ready=1;});\n"
hook=hook.replace("fr_();window.__ready=1;\n","",1)
j=s.rindex('</script>'); t=s[:j]+hook+s[j:]
open('t/newt.html','w').write(t.replace('new THREE.WebGLRenderer({','new THREE.WebGLRenderer({preserveDrawingBuffer:true,',1))
