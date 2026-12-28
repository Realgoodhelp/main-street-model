p='/home/claude/main-street-model/index.html'; s=open(p).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:100]); s=s.replace(a,b)
def cut(a,b,new):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); i=s.index(a); j=s.index(b,i); s=s[:i]+new+s[j:]
# --- openings through the outside walls of every unit
cut("// real openings through unit 1's","function box(X0","""// real openings through the outside walls of every unit: [X0,X1,Y0,Y1,z0,z1]; every wall box is split around them
const unitOfOpening=o=>M.units.find(v=>v.blk===o.blk&&o.lx>=v.lx0-1400&&o.lx<=v.lx1+1&&(o.face!=='S'||Math.abs(o.lx-v.lx0)>50))||M.units.filter(v=>v.blk===o.blk).pop();   // past the east end wall: the last unit
const HOLES=[]; for(const o of M.openings){ const u=unitOfOpening(o), B=M.blocks[o.blk], s=B.side, F=B.front, w=o.w/2, z0=u.ffl+o.sill/1000, z1=z0+o.h/1000;
  const put=(x0,x1,a,b)=>HOLES.push([x0,x1,Math.min(F+s*a,F+s*b),Math.max(F+s*a,F+s*b),z0,z1]), X=B.x0+o.lx;
  if(o.face==='F') put(X-w,X+w,-125,240); else if(o.face==='R') o.code.includes('SGD') ? put(X-w,X+w,7195,7560) : put(X-w,X+w,9600,9910);
  else if(o.face==='W') put(B.x0-65,B.x0+240,o.ly-w,o.ly+w); else if(o.face==='E') put(u.x1-240,u.x1+65,o.ly-w,o.ly+w);
  else { const bedRight=M.recess[o.blk].some(([a,b])=>Math.abs(o.lx-b)<60); bedRight ? put(X-70,X+95,o.ly-w,o.ly+w) : put(X-95,X+70,o.ly-w,o.ly+w); } }
const OLD={}; M.units.forEach(u=>OLD[u.n]=[]);   // each unit's plain walls, floors and ceiling: hidden while its furnished rooms are in (they still stop you walking through walls)
const oldOf=(blk,xs)=>{ const a=Math.min(...xs), b=Math.max(...xs), u=M.units.find(v=>v.blk===blk&&a>=v.lx0-1&&b<=v.lx1+1); return u?OLD[u.n]:[]; };
""")
r("      return m; } }","      if(opt.pieces&&m) return m; return m; } }"); r("      if(opt.pieces&&m) return m; return m; } }","      return m; } }")
r("(opt.parent||root).add(m); return m;\n}","(opt.parent||root).add(m); if(opt.pieces) opt.pieces.push(m); return m;\n}")
r("  const th=Math.abs(fixed1-fixed0)/1000;","""  if(axis==='X') for(const h of HOLES) if(h[0]>=Math.min(a0,a1)-1&&h[1]<=Math.max(a0,a1)+1&&h[2]<Math.max(fixed0,fixed1)&&h[3]>Math.min(fixed0,fixed1)){ const a=h[0]/1000,b=h[1]/1000,c=h[4]-DATUM,d=h[5]-DATUM;
    sh.holes.push(new THREE.Path([new THREE.Vector2(a,c),new THREE.Vector2(b,c),new THREE.Vector2(b,d),new THREE.Vector2(a,d)])); }
  const th=Math.abs(fixed1-fixed0)/1000;""")
r("  if(u.n===1) U1OLD.push(...root.children.slice(old0)","  OLD[u.n].push(...root.children.slice(old0)")
r("if(u.n===1) U1OLD.push(root.children[root.children.length-1]);","OLD[u.n].push(root.children[root.children.length-1]);")
r("if(blk==='A'&&Math.max(...r[0].map(p=>p[0]))<7951) U1OLD.push(root.children[root.children.length-1]);","oldOf(blk,r[0].map(p=>p[0])).push(root.children[root.children.length-1]);")
r("if(blk==='A'&&Math.max(...r[0].map(p=>p[0]))<7951) U1OLD.push(m);","oldOf(blk,r[0].map(p=>p[0])).push(m);")
r("  const sh=new THREE.Shape(); sh.moveTo(a0/1000, zb-DATUM);","""  if(axis==='X'){ const p=Math.min(a0,a1), q=Math.max(a0,a1); for(const h of HOLES) if(h[2]<Math.max(fixed0,fixed1)&&h[3]>Math.min(fixed0,fixed1)&&h[0]<q-1&&h[1]>p+1&&(h[0]<p-1||h[1]>q+1)&&zAt(q)>h[5]&&zb<h[4]){   // an opening that runs on into the next wall piece
      const u=Math.max(p,h[0]), v=Math.min(q,h[1]); if(u-p>1) slopedWall(axis,p,u,fixed0,fixed1,zAt,zb,mat); if(q-v>1) slopedWall(axis,v,q,fixed0,fixed1,zAt,zb,mat);
      slopedWall(axis,u,v,fixed0,fixed1,()=>h[4],zb,mat); return slopedWall(axis,u,v,fixed0,fixed1,zAt,h[5],mat); } }
  const sh=new THREE.Shape(); sh.moveTo(a0/1000, zb-DATUM);""")
# --- feature panels: pieces around the windows keep one continuous pattern
r("  const pm=box(f.X0,f.X1,f.Y-s*120,f.Y+s*WT,lowFfl-0.35,lowFfl+f.h/1000,mat);\n  pm.material=","  const pcs=[], pz0=lowFfl-0.35, pz1=lowFfl+f.h/1000; box(f.X0,f.X1,f.Y-s*120,f.Y+s*WT,pz0,pz1,mat,{pieces:pcs});\n  for(const pm of pcs){ const P=pm.geometry.attributes.position, U=pm.geometry.attributes.uv; for(let i=16;i<24;i++){ const x=(P.getX(i)+pm.position.x-f.X0/1000)/((f.X1-f.X0)/1000), v=(P.getY(i)+pm.position.y+DATUM-pz0)/(pz1-pz0); U.setXY(i,i<20?x:1-x,v); }\n  pm.material=")
r("s>0?mat:MAT.surf, s>0?MAT.surf:mat];","s>0?mat:MAT.surf, s>0?MAT.surf:mat]; }")
# --- windows: dark glass from a distance, see-through while the unit's rooms are in
r("function instanced(geo,mat,mats){ if(!geo||!mats.length) return;","function instanced(geo,mat,mats){ if(!geo||!mats.length) return null;"); r("root.add(im); }\nfunction applySet","root.add(im); return im; }\nfunction applySet")
r("const SGDI={}, WINI={}, WINC={};   // WINC: windows of the furnished unit, with see-through glass","const SGDI={}, WINI={}, GLS={};   // GLS: glass and fly screens per unit, so they can turn see-through while you look in")
i=s.index("u=M.units.find(v=>v.blk===o.blk&&o.lx>=v.lx0-1400&&o.lx<=v.lx1+1)||",s.index("const SGDI={}")); j=s.index(";",i); s=s[:i]+"u=unitOfOpening(o)"+s[j:]
r("    (u.n===1&&o.blk==='A' ? WINC : WINI)[o.code]??=[]; (u.n===1&&o.blk==='A' ? WINC : WINI)[o.code].push(new THREE.Matrix4()","    ((GLS[u.n]??={})['win_'+o.code]??=[]).push(...((WINI[o.code]??=[]).push(new THREE.Matrix4()")
i=s.index("((GLS[u.n]??={})['win_'"); j=s.index("continue; }",i); blk=s[i:j]; blk=blk.replace("((GLS[u.n]??={})['win_'+o.code]??=[]).push(...((WINI[o.code]??=[]).push(","const mx=",1).rstrip(); assert blk.endswith("));") ; blk=blk[:-2]+"; (WINI[o.code]??=[]).push(mx); ((GLS[u.n]??={})['win_'+o.code]??=[]).push(mx);\n    "; s=s[:i]+blk+s[j:]
r("    (SGDI[k]??=[]).push(new THREE.Matrix4().compose(c,","    const mx=new THREE.Matrix4().compose(c,")
i=s.index("    const mx=new THREE.Matrix4().compose(c,"); j=s.index("continue; }",i); blk=s[i:j].rstrip(); assert blk.endswith("));"); s=s[:i]+blk[:-2]+"; (SGDI[k]??=[]).push(mx); ((GLS[u.n]??={})[k]??=[]).push(mx);\n    "+s[j:]
cut("for(const k in SGDI){ instanced(","// ---------- furnished unit 1","""for(const k in SGDI) instanced(PARTS[k+'_frame'],PARTMAT,SGDI[k]);
for(const k in WINI) instanced(PARTS['win_'+k+'_frame'],PARTMAT,WINI[k]);
const GLASSOF={}; { const scr=new THREE.MeshStandardMaterial({color:'#1e1f1d',transparent:true,opacity:.55,roughness:1});
  const clear=new THREE.MeshPhysicalMaterial({color:'#39444b',transparent:true,opacity:.07,roughness:.02,metalness:0,envMapIntensity:.8,side:THREE.DoubleSide,depthWrite:false});
  const scc=new THREE.MeshStandardMaterial({color:'#1e1f1d',transparent:true,opacity:.18,roughness:1,depthWrite:false});
  for(const n in GLS){ const g=GLASSOF[n]={dark:[],clear:[]}; for(const k in GLS[n]){ const gl=PARTS[k+'_glass'], sg=PARTS[k+'_screen'];
      g.dark.push(instanced(gl,MAT.glass,GLS[n][k])); g.clear.push(instanced(gl,clear,GLS[n][k]));
      if(sg&&sg.index.count){ g.dark.push(instanced(sg,scr,GLS[n][k])); g.clear.push(instanced(sg,scc,GLS[n][k])); } }
    for(const m of g.clear){ m.visible=false; m.castShadow=false; } } }
""")
# --- the rooms
js=open('/home/claude/rooms.js').read()
cut("// ---------- furnished unit 1","// ---------- site ----------",js)
cut('<button id="inside">','</button>','<span id="inside"><button id="insideBtn">Step inside</button><select id="insideSel" aria-label="Which unit to step inside"></select></span>'); s=s.replace('</select></span></button>','</select></span>')
cut("#inside{","\n","#inside{position:absolute;bottom:calc(16px + env(safe-area-inset-bottom,0px));left:50%;transform:translateX(-50%);z-index:5;white-space:nowrap;display:flex;box-shadow:0 1px 6px rgba(0,0,0,.25);border-radius:4px;background:#fff}\n#inside[hidden]{display:none}\n#inside button,#inside select{background:#fff;color:#1b2026;font:inherit;font-weight:600;border:0;min-height:34px;padding:0 10px;border-radius:4px;cursor:pointer}\n#inside select{border-left:1px solid #d9dcdf;border-radius:0 4px 4px 0;padding:0 6px}")
open(p,'w').write(s)
