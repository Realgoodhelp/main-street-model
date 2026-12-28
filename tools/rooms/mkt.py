s=open('/home/claude/main-street-model/index.html').read()
hook='''
renderer.setAnimationLoop(null);
const fr_=()=>{compassStep();skyMesh.position.copy(camera.position);renderer.render(scene,camera);};
window.__w=(X,Y,z,lx,ly,zl,fov)=>{anim=null;camera.near=.05;camera.position.copy(toW(X,Y,z));setLook(toW(lx,ly,zl));camera.fov=fov||50;camera.updateProjectionMatrix();camera.updateMatrixWorld();for(let k=0;k<40;k++){window.__teleport=true;walkStep();}fr_();};
window.__load=async(l)=>{ for(const n of Object.keys(ROOMS)) if(!l.includes(+n)) dropUnit(+n); await new Promise(r=>setTimeout(r,300)); const o=[]; for(const n of l){ await loadUnit(n).ready; o.push(n+(ROOMS[n].group?' ok':' FAILED')); } return o; };
window.__u=(n,x,y,a,b,z=1.6,zl=1.0,fov=66)=>{ const u=unitByN[n],W=inUnit(u,FURN[n].mir),p=W(x+FURN[n].dx,y,z),q=W(a+FURN[n].dx,b,zl); camera.near=.05; camera.position.copy(p); setLook(q); camera.fov=fov; camera.updateProjectionMatrix(); camera.updateMatrixWorld(); for(let k=0;k<40;k++){window.__teleport=true;walkStep();} for(const l of LABELS) l.visible=false; fr_(); };
window.__walk=(n,path)=>{ const u=unitByN[n],w=inUnit(u,FURN[n].mir),W=([x,y])=>w(x+FURN[n].dx,y,1.6), out=[]; camera.position.copy(W(path[0])); lastSafe.copy(camera.position); for(let i=0;i<60;i++){window.__teleport=true;walkStep();} for(const q of path.slice(1)){ const T=W(q); for(let i=0;i<400;i++){ const d=T.clone().sub(camera.position); d.y=0; if(d.length()<.06) break; camera.position.add(d.setLength(Math.min(.05,d.length()))); walkStep(); } const e=T.clone().sub(camera.position); e.y=0; if(e.length()>=.35) out.push('STUCK at '+q.join(',')+' '+e.length().toFixed(2)); } return n+': '+(out.join('; ')||'all ok'); };
fr_();window.__ready=1;
'''
j=s.rindex('</script>'); s=s[:j]+hook+s[j:]
open('/home/claude/t/tt.html','w').write(s.replace('new THREE.WebGLRenderer({','new THREE.WebGLRenderer({preserveDrawingBuffer:true,',1))
