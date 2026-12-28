import bpy,sys,numpy as np,time,math
LAY,which,LR,AR,SPP=sys.argv[-5],sys.argv[-4],int(sys.argv[-3]),int(sys.argv[-2]),int(sys.argv[-1])
bpy.ops.wm.open_mainfile(filepath='/home/claude/room/'+LAY+'.blend'); S=bpy.context.scene; o=bpy.data.objects[which]; vl=bpy.context.view_layer
for x in bpy.data.objects: x.select_set(False)
o.select_set(True); vl.objects.active=o
me=o.data; me.uv_layers.new(name='uv')
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.smart_project(angle_limit=math.radians(60),island_margin=0.0,area_weight=.3); bpy.ops.object.mode_set(mode='OBJECT')
uv=me.uv_layers[0].data
# give the floor more pixels
if which in('B1_SHELL','B2_SHELL'):
    k=[i for i,m in enumerate(me.materials) if m.name=='carpet'][0]
    for p in me.polygons:
        if p.material_index==k:
            for l in p.loop_indices: uv[l].uv=uv[l].uv*1.7
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=5.0/LR); bpy.ops.object.mode_set(mode='OBJECT')
def img(n,r):
    i=bpy.data.images.new(n,r,r,float_buffer=True,alpha=False); i.colorspace_settings.name='Linear Rec.709' if 'Linear Rec.709' in [e.name for e in type(i.colorspace_settings).bl_rna.properties['name'].enum_items] else 'Non-Color'; return i
def bake(i,typ,filt,spp,mg):
    for m in me.materials:
        nt=m.node_tree; n=nt.nodes.get('BK') or nt.nodes.new('ShaderNodeTexImage'); n.name='BK'; n.image=i; nt.nodes.active=n
    S.cycles.samples=spp; S.cycles.use_adaptive_sampling=False; t=time.time()
    bpy.ops.object.bake(type=typ,pass_filter=filt,margin=mg,use_clear=True); print(which,typ,filt,round(time.time()-t),'s',flush=True)
    a=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1],i.size[0],4)[:,:,:3].copy()
A=bake(img('alb',AR),'DIFFUSE',{'COLOR'},6,0); E=bake(img('emi',LR),'EMIT',set(),2,8)
N=bake(img('nor',LR),'NORMAL',set(),2,0); Q=bake(img('pos',LR),'POSITION',set(),1,0)
L=bake(img('lig',LR),'DIFFUSE',{'DIRECT','INDIRECT'},SPP,0)
np.savez('/home/claude/room/'+LAY+'_'+which+'.npz',A=A,E=E,L=L,N=N,Q=Q)
# geometry
me.calc_loop_triangles(); nl=len(me.loops); U=np.empty(nl*2,np.float32); me.uv_layers[0].data.foreach_get('uv',U); U=U.reshape(-1,2); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi)
co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
tl=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',tl)
key=np.concatenate([vi[:,None],np.round(U*65535).astype(np.int32)],1); u,inv=np.unique(key,axis=0,return_inverse=True)
P=np.round(co[u[:,0]]*3000).astype(np.int16); T=np.clip(u[:,1:],0,65535).astype(np.uint16); I=inv.reshape(-1)[tl].astype(np.uint32)
with open('/home/claude/room/'+LAY+'_'+which+'.bin','wb') as f: f.write(np.array([len(P),len(I)],np.uint32).tobytes()+P.tobytes()+(b'\0'*((-6*len(P))%4))+T.tobytes()+I.tobytes())
print(which,'verts',len(P),'tris',len(I)//3)
