import bpy,math,random,sys,os
from mathutils import Vector,noise,Matrix
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=bpy.context
H=2.676

def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(name,col,rough=.8,bump=None,col2=None,scale=30,stretch=(1,1,1),emit=0,detail=6,mix=.5):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=srgb(col); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=.2
    if emit: b.inputs['Emission Color'].default_value=srgb(col); b.inputs['Emission Strength'].default_value=emit
    if bump or col2:
        t=n.nodes.new('ShaderNodeTexCoord'); mp=n.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
        nz=n.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=detail
        n.links.new(t.outputs['Object'],mp.inputs[0]); n.links.new(mp.outputs[0],nz.inputs['Vector'])
        if col2:
            r=n.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.5-mix/2; r.color_ramp.elements[1].position=.5+mix/2
            r.color_ramp.elements[0].color=srgb(col); r.color_ramp.elements[1].color=srgb(col2); n.links.new(nz.outputs[0],r.inputs[0]); n.links.new(r.outputs[0],b.inputs['Base Color'])
        if bump:
            bp=n.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.004; n.links.new(nz.outputs[0],bp.inputs['Height']); n.links.new(bp.outputs[0],b.inputs['Normal'])
    return m
WALL=mat('wall','#efece5',.9); CEIL=mat('ceil','#f7f6f3',.95); TRIM=mat('trim','#f6f5f1',.5); DOORW=mat('doorw','#f3f1ec',.45)
CARPET=mat('carpet','#a9a39a',1,.9,'#bcb6ad',160,mix=.35)
OAKX=mat('oakx','#b98552',.5,.1,'#d2a273',5,(1,14,14)); OAKY=mat('oaky','#b98552',.5,.1,'#d2a273',5,(14,1,14)); OAKZ=mat('oakz','#b98552',.5,.1,'#d2a273',5,(14,14,1))
LINEN=mat('linen','#f1eee8',.95,.35,'#f7f5f0',90); SHEET=mat('sheet','#f6f4ef',.95,.2,'#fbfaf7',60)
NAVY=mat('navy','#2d3b50',.95,.6,'#3a4a62',130); NAVYH=mat('navyh','#333f54',.9,.5,'#3e4c63',120); BEIGE=mat('beige','#d9cdbb',.95,.6,'#e6dccd',130)
RUG=mat('rug','#e3ddd2',1,1.0,'#efeae1',120); RUGL=mat('rugl','#c9bfb0',1,1.0,'#d5ccbe',120)
SHADE=mat('shade','#fff6e6',.6,emit=1.6); BRASS=mat('brass','#b08d57',.35); STEEL=mat('steel','#c9ccce',.35); DARK=mat('dark','#2b2f33',.5)
LEAF=mat('leaf','#3f6b35',.6,None,'#6d9450',12); POT=mat('pot','#e9e5dc',.7); SOIL=mat('soil','#3b2d22',1); PAPER=mat('paper','#eae6dd',.9); ART=mat('art','#7f96b2',.9,None,'#dfe3e4',4,mix=.25)
BLIND=mat('blind','#f1efe9',.9)
def add(o,group,m=None,smooth=False,bevel=0,seg=3):
    if m is not None: o.data.materials.clear(); o.data.materials.append(m)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=seg; b.limit_method='ANGLE'
    if smooth or bevel:
        for p in o.data.polygons: p.use_smooth=True
    group.append(o); return o
def mesh(name,v,f):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); return o
def bx(g,x0,x1,y0,y1,z0,z1,m,bevel=0,seg=3):
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    f=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    return add(mesh('bx',v,f),g,m,False,bevel,seg)
def quad(g,a,b,c,d,m,to=(1.785,1.6,1.3)):
    A,B,C_=Vector(a),Vector(b),Vector(c); n=(B-A).cross(C_-A)
    if n.dot(Vector(to)-(A+C_)/2)<0: a,b,c,d=d,c,b,a          # always face the room
    return add(mesh('q',[a,b,c,d],[(0,1,2,3)]),g,m)
def cyl(g,x,y,z0,z1,r,m,r2=None,seg=32,axis=None):
    r2=r if r2 is None else r2; v=[];f=[]
    for k,(z,rr) in enumerate(((z0,r),(z1,r2))): v+=[(x+rr*math.cos(2*math.pi*i/seg),y+rr*math.sin(2*math.pi*i/seg),z) for i in range(seg)]
    f=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]+[tuple(range(seg-1,-1,-1)),tuple(range(seg,2*seg))]
    return add(mesh('cy',v,f),g,m,True,.002 if r>.01 else 0,2)
def lathe(g,x,y,prof,m,seg=36):
    v=[(x+r*math.cos(2*math.pi*i/seg),y+r*math.sin(2*math.pi*i/seg),z) for r,z in prof for i in range(seg)]
    n=len(prof); f=[(k*seg+i,k*seg+(i+1)%seg,(k+1)*seg+(i+1)%seg,(k+1)*seg+i) for k in range(n-1) for i in range(seg)]+[tuple(range(seg-1,-1,-1)),tuple(range((n-1)*seg,n*seg))]
    return add(mesh('la',v,f),g,m,True)

def join(objs,name):
    import bmesh
    out=bpy.data.meshes.new(name); mats=[]; V=[];F=[];MI=[];SM=[]
    for o in objs:
        e=o.evaluated_get(C.evaluated_depsgraph_get()); m=e.to_mesh(); mw=o.matrix_world; b=len(V); V+=[tuple(mw@q.co) for q in m.vertices]
        for p in m.polygons:
            F.append(tuple(b+i for i in p.vertices)); mm=o.data.materials[p.material_index] if o.data.materials else None
            if mm not in mats: mats.append(mm)
            MI.append(mats.index(mm)); SM.append(p.use_smooth)
        e.to_mesh_clear()
    out.from_pydata(V,[],F)
    for m in mats: out.materials.append(m)
    out.polygons.foreach_set('material_index',MI); out.polygons.foreach_set('use_smooth',SM); out.update()
    ob=bpy.data.objects.new(name,out); S.collection.objects.link(ob)
    for o in objs: bpy.data.objects.remove(o)
    out.set_sharp_from_angle(angle=math.radians(45)); return ob
