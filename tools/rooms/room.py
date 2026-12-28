import bpy,math,random,sys,os
from mathutils import Vector,noise,Matrix
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=bpy.context
W,D,H=3.57,3.277,2.676        # lx 4260..7830, ly 6380..9657
SHELL=[];FURN=[]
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
# ---------------- shell (single-sided faces looking in)
def wall_with_hole(axis,c,a0,a1,h0,h1,z0,z1,depth,flip):
    """wall plane axis=const c, from a0..a1, hole h0..h1 x z0..z1, reveal going 'depth' outward"""
    P=(lambda a,z,off=0:(a,c+off,z)) if axis=='y' else (lambda a,z,off=0:(c+off,a,z))
    R=[]
    for (p0,p1,q0,q1) in ((a0,h0,0,H),(h1,a1,0,H),(h0,h1,0,z0),(h0,h1,z1,H)):
        if p1-p0<1e-4: continue
        q=[P(p0,q0),P(p1,q0),P(p1,q1),P(p0,q1)]; quad(SHELL,*(q if not flip else q[::-1]),WALL)
    rev=[[P(h0,z0),P(h0,z0,depth),P(h1,z0,depth),P(h1,z0)],[P(h0,z1),P(h1,z1),P(h1,z1,depth),P(h0,z1,depth)],[P(h0,z0),P(h0,z1),P(h0,z1,depth),P(h0,z0,depth)],[P(h1,z0),P(h1,z0,depth),P(h1,z1,depth),P(h1,z1)]]
    ctr=P((h0+h1)/2,(z0+z1)/2,depth/2)
    for k,q in enumerate(rev): quad(SHELL,*q,TRIM if k==0 else WALL,ctr)
quad(SHELL,(0,-.0,0),(W,0,0),(W,D,0),(0,D,0),CARPET)
quad(SHELL,(0,0,H),(0,D,H),(W,D,H),(W,0,H),CEIL)
RW=(1.035,2.535,.9,2.1); SW=(1.52,3.03,1.5,2.1)     # rear window (x), side window (y)
wall_with_hole('y',D,0,W,RW[0],RW[1],RW[2],RW[3],.235,True)
# west wall: doorway .07-.942 then wall with the side window
for q in ((0,.07,0,H),(.07,.942,2.04,H)): quad(SHELL,(0,q[0],q[2]),(0,q[0],q[3]),(0,q[1],q[3]),(0,q[1],q[2]),WALL)
wall_with_hole('x',0,.942,D,SW[0],SW[1],SW[2],SW[3],-.1,True)
quad(SHELL,(W,0,0),(W,D,0),(W,D,H),(W,0,H),WALL)
quad(SHELL,(0,0,0),(.65,0,0),(.65,0,H),(0,0,H),WALL); quad(SHELL,(3.52,0,0),(W,0,0),(W,0,H),(3.52,0,H),WALL); quad(SHELL,(.65,0,2.12),(3.52,0,2.12),(3.52,0,H),(.65,0,H),WALL)
# doorway frame and architraves (room side + lining)
for y0,y1 in((.07,.09),(.922,.942)): bx(SHELL,-.075,.004,y0,y1,0,2.04,TRIM)
bx(SHELL,-.075,.004,.07,.942,2.02,2.04,TRIM)
for y0,y1,z0,z1 in((.012,.075,0,2.1),(.937,1.0,0,2.1),(.012,1.0,2.035,2.1)): bx(SHELL,.0,.016,y0,y1,z0,z1,TRIM,.004,2)
# skirting 67 mm, small cornice
def skirt(x0,x1,y0,y1): bx(SHELL,x0,x1,y0,y1,0,.067,TRIM,.004,2)
skirt(0,.012,1.0,D); skirt(0,W,D-.012,D); skirt(W-.012,W,0,D); 
for x0,x1,y0,y1 in((0,.055,0,D),(W-.055,W,0,D),(0,W,D-.055,D),(0,W,0,.055)): 
    o=bx(SHELL,x0,x1,y0,y1,H-.055,H,CEIL,.03,4)
# window sill boards + architraves
bx(SHELL,RW[0]-.06,RW[1]+.06,D-.02,D+.2,RW[2]-.018,RW[2]+.002,TRIM,.005,2)
for a in((RW[0]-.05,RW[0],D-.014,D,RW[2]-.05,RW[3]+.05),(RW[1],RW[1]+.05,D-.014,D,RW[2]-.05,RW[3]+.05),(RW[0]-.05,RW[1]+.05,D-.014,D,RW[3],RW[3]+.05),(RW[0]-.05,RW[1]+.05,D-.014,D,RW[2]-.068,RW[2]-.018)): bx(SHELL,*a,TRIM,.003,2)
for a in((0,.014,SW[0]-.05,SW[0],SW[2]-.05,SW[3]+.05),(0,.014,SW[1],SW[1]+.05,SW[2]-.05,SW[3]+.05),(0,.014,SW[0]-.05,SW[1]+.05,SW[3],SW[3]+.05),(0,.014,SW[0]-.05,SW[1]+.05,SW[2]-.05,SW[2])): bx(SHELL,*a,TRIM,.003,2)
# roller blinds rolled up at the head
def roll(axis,p0,p1,c,z,drop):
    r=.022; seg=16; v=[];f=[]
    for a in(p0,p1):
        for i in range(seg):
            t=2*math.pi*i/seg; q=(c+r*math.cos(t),z+r*math.sin(t)); v.append((a,q[0],q[1]) if axis=='x' else (q[0],a,q[1]))
    f=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]; add(mesh('r',v,f),SHELL,BLIND,True)
    if axis=='x': bx(SHELL,p0,p1,c-.0015-r,c+.0015-r,z-drop,z,BLIND); bx(SHELL,p0,p1,c-r-.006,c-r+.006,z-drop-.022,z-drop,TRIM,.003,2)
    else: bx(SHELL,c+r-.0015,c+r+.0015,p0,p1,z-drop,z,BLIND); bx(SHELL,c+r-.006,c+r+.006,p0,p1,z-drop-.022,z-drop,TRIM,.003,2)
roll('x',RW[0]+.02,RW[1]-.02,D+.06,RW[3]-.03,.2)
# robe sliding doors: three white panels in slim frames, centre one in front
bw=(3.52-.65)/3
for i in range(3):
    x0=.65+i*bw-(.02 if i else 0); x1=.65+(i+1)*bw+(.02 if i<2 else 0); y=-.022 if i==1 else -.055
    bx(SHELL,x0,x1,y-.018,y,.012,2.1,DOORW,.002,2)
    for a,b in((x0,x0+.028),(x1-.028,x1)): bx(SHELL,a,b,y-.002,y+.01,.012,2.1,STEEL,.003,2)
    bx(SHELL,x0,x1,y-.002,y+.008,.012,.045,STEEL,.002,2); bx(SHELL,x0,x1,y-.002,y+.008,2.07,2.1,STEEL,.002,2)
bx(SHELL,.65,3.52,-.075,.002,2.09,2.125,STEEL,.002,2); bx(SHELL,.65,3.52,-.075,.0,0,.012,STEEL)
# bedroom door, open 90 deg against the robe side as on the plan
bx(SHELL,.03,.895,.05,.087,.01,2.03,DOORW,.003,2)
for z0,z1 in((.2,.92),(1.06,1.86)):
    for x0,x1 in((.15,.42),(.5,.77)): bx(SHELL,x0,x1,.085,.092,z0,z1,DOORW,.006,3)
for y0,y1 in((.088,.13),): bx(SHELL,.825,.845,y0,y1,.99,1.01,STEEL,.004,2); bx(SHELL,.72,.845,.122,.136,.992,1.008,STEEL,.005,2)
# ceiling fan
fx,fy=1.785,1.66
cyl(SHELL,fx,fy,H-.05,H,.07,TRIM); cyl(SHELL,fx,fy,H-.26,H-.05,.013,TRIM); lathe(SHELL,fx,fy,[(.03,H-.25),(.095,H-.265),(.11,H-.3),(.1,H-.34),(.05,H-.355)][::-1],TRIM)
for k in range(4):
    a=math.radians(22+90*k); o=bx(SHELL,.1,.62,-.062,.062,-.004,.004,TRIM,.003,2); o.matrix_world=Matrix.Translation((fx,fy,H-.305))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(math.radians(9),4,'X')
# downlights
for x,y in((.8,.85),(2.8,.85),(.8,2.45),(2.8,2.45)):
    cyl(SHELL,x,y,H-.006,H+.001,.045,TRIM)
# ---------------- furniture
BY=1.558
# rug with woven lines
bx(FURN,.87,2.45,.42,2.6,.001,.013,RUG,.005,2)
for i in range(7):
    y=.62+i*.297; quad(FURN,(.95,y,.0137),(2.4,y,.0137),(2.4,y+.02,.0137),(.95,y+.02,.0137),RUGL)
# upholstered headboard with vertical channels
hb0,hb1=BY-.86,BY+.86; n=8
for i in range(n):
    a=hb0+(hb1-hb0)*i/n; b=hb0+(hb1-hb0)*(i+1)/n; bx(FURN,W-.095,W-.018,a+.001,b-.001,.12,1.16,NAVYH,.022,5)
# base, legs, mattress
bx(FURN,1.33,W-.1,BY-.775,BY+.775,.12,.34,LINEN,.02,4)
for x in(1.42,3.3):
    for y in(BY-.68,BY+.68): cyl(FURN,x,y,0.001,.12,.022,OAKZ,.028,16)
mt=bx(FURN,1.32,W-.1,BY-.78,BY+.78,.345,.6,SHEET,.05,6)
# duvet draped with a cloth simulation
nx,ny=84,96; x0,x1=1.12,2.86; y0,y1=BY-1.1,BY+1.1
v=[(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,.68+.006*noise.noise(Vector((i*.13,j*.13,1)))) for j in range(ny+1) for i in range(nx+1)]
f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx) if not (i<16 and min(j,ny-1-j)<14 and ((16-i)/16)**2+((14-min(j,ny-1-j))/14)**2>1)]
dv=mesh('duvet',v,f)
col=bx([],1.3,W-.1,BY-.79,BY+.79,.12,.612,None,.05,6); cm=col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.012; col.collision.cloth_friction=30
fl=bx([],-1,5,-1,5,-.2,.015,None); fl.modifiers.new('c','COLLISION')
c=dv.modifiers.new('cl','CLOTH'); st=c.settings; st.quality=8; st.mass=.35; st.tension_stiffness=12; st.compression_stiffness=12; st.bending_stiffness=1.6; st.air_damping=2; c.collision_settings.distance_min=.012; c.collision_settings.use_self_collision=False
S.frame_start=1; S.frame_end=60
for fr in range(1,61): S.frame_set(fr)
dg=C.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(dv.evaluated_get(dg)); 
dv.modifiers.clear(); dv.data=me
for o in(col,fl): bpy.data.objects.remove(o)
co=[p.co.copy() for p in dv.data.vertices]; no=[p.normal.copy() for p in dv.data.vertices]
sgn=1 if sum(q.z for q in no)>0 else -1
print('duvet z',min(p.z for p in co),max(p.z for p in co))
def strip(name,xa,xb,off,m,g,ext=0):
    keep=[k for k,p in enumerate(f) if all(xa<=v[q][0]<=xb for q in p)]
    ids=sorted({q for k in keep for q in f[k]}); mp={q:i for i,q in enumerate(ids)}
    o=mesh(name,[tuple(co[q]+no[q]*sgn*off) for q in ids],[tuple(mp[q] for q in f[k]) for k in keep]); add(o,g,m,True)
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.014; s.offset=1 if sgn>0 else -1
    b=o.modifiers.new('ss','SUBSURF'); b.levels=b.render_levels=0
    return o
strip('duvet',0,9,.0,LINEN,FURN); bpy.data.objects.remove(dv)
strip('fold',2.5,2.87,.017,SHEET,FURN)
strip('throw',1.4,1.93,.017,NAVY,FURN)
# pillows
def pillow(cx,cy,cz,w,d,t,rx,ry,rz,m,seed=0):
    n=26; vs=[];fs=[]
    for s in(1,-1):
        for j in range(n+1):
            for i in range(n+1):
                u=-1+2*i/n; q=-1+2*j/n; e=max(0,(1-abs(u)**2.6))**.55*max(0,(1-abs(q)**2.6))**.55
                pin=1-.07*(abs(u)**3)*(1-abs(q)**2)-0; pin2=1-.07*(abs(q)**3)*(1-abs(u)**2)
                z=s*t/2*e*(1+.10*noise.noise(Vector((u*2.2+seed,q*2.2,s*3))))+.006*noise.noise(Vector((u*6+seed,q*6,2)))*e
                vs.append((u*w/2*pin2,q*d/2*pin,z))
    N=(n+1)**2
    for j in range(n):
        for i in range(n):
            a=j*(n+1)+i; fs.append((a,a+1,a+n+2,a+n+1)); fs.append((N+a,N+a+n+1,N+a+n+2,N+a+1))
    o=add(mesh('pil',vs,fs),FURN,m,True)
    o.matrix_world=Matrix.Translation((cx,cy,cz))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X'); return o
r=math.radians
for sy in(-1,1):
    pillow(3.2,BY+sy*.38,.73,.48,.7,.17,0,r(-28),r(1.5*sy),SHEET,sy)
    pillow(3.05,BY+sy*.37,.775,.46,.66,.16,0,r(-50),r(-3*sy),LINEN,sy+5)
    pillow(2.9,BY+sy*.33,.79,.44,.46,.15,0,r(-60),r(4*sy),NAVY,sy+9)
pillow(2.76,BY+.02,.745,.28,.46,.13,0,r(-58),r(2),BEIGE,20)
# bedside tables with a drawer, lamp each; book on one
for k,yc in enumerate((BY-1.05,BY+1.05)):
    a,b=yc-.22,yc+.22; X0,X1=W-.45,W-.02
    bx(FURN,X0,X1,a,b,.5,.522,OAKY,.004,2); bx(FURN,X0,X1,a,b,.3,.318,OAKY,.003,2)
    for q in(a,b-.018): bx(FURN,X0,X1,q,q+.018,.318,.5,OAKX,.002,2)
    bx(FURN,X1-.012,X1,a,b,.318,.5,OAKY); bx(FURN,X0+.006,X0+.024,a+.02,b-.02,.322,.496,OAKY,.003,2); bx(FURN,X0-.012,X0+.006,yc-.05,yc+.05,.405,.415,BRASS,.003,2)
    for x in(X0+.03,X1-.03):
        for y in(a+.03,b-.03): cyl(FURN,x,y,.001,.3,.011,OAKZ,.016,14)
    lx,ly=W-.2,yc+.03*(1 if k else -1)
    lathe(FURN,lx,ly,[(.055,.522),(.06,.53),(.045,.55),(.022,.575),(.02,.6)],POT); 
    pr=[(.001+.105*math.sin(math.pi*i/14),.70-.105*math.cos(math.pi*i/14)) for i in range(15)]; lathe(FURN,lx,ly,pr,SHADE)
bx(FURN,W-.42,W-.28,BY+.93,BY+1.13,.523,.545,NAVYH,.002,2); bx(FURN,W-.415,W-.285,BY+.94,BY+1.12,.545,.562,PAPER,.002,2)
# chest under the high side window
cx0,cx1,cy0,cy1=.03,.80,D-.55,D-.03
bx(FURN,cx0-.01,cx1+.01,cy0-.012,cy1,.76,.785,OAKX,.004,2); bx(FURN,cx0,cx1,cy0,cy1,.14,.76,OAKX,.003,2)
for i in range(3):
    z=.155+i*.2; bx(FURN,cx0+.012,cx1-.012,cy0-.014,cy0,z,z+.19,OAKX,.003,2); bx(FURN,(cx0+cx1)/2-.07,(cx0+cx1)/2+.07,cy0-.026,cy0-.012,z+.13,z+.14,BRASS,.003,2)
for x in(cx0+.05,cx1-.05):
    for y in(cy0+.05,cy1-.05): cyl(FURN,x,y,.001,.14,.014,OAKZ,.02,14)
# framed print leaning on the wall, plant
fo=[bx(FURN,-.15,.15,-.01,.01,0,.38,OAKX,.003,2),bx(FURN,-.132,.132,-.0125,-.0095,.018,.362,PAPER),bx(FURN,-.09,.09,-.0135,-.012,.075,.305,ART)]
for o in fo: o.matrix_world=Matrix.Translation((.24,D-.13,.786))@Matrix.Rotation(r(-11),4,'X')
px,py=.62,D-.28
lathe(FURN,px,py,[(.05,.785),(.062,.8),(.075,.88),(.078,.9),(.07,.9),(.066,.885)],POT); cyl(FURN,px,py,.87,.885,.066,SOIL)
vs=[];fs=[]
for k in range(120):
    a=random.uniform(0,6.283); el=random.uniform(.25,1.45); L=random.uniform(.09,.2); w=random.uniform(.018,.03)
    d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); s_=d.cross(Vector((0,0,1))).normalized(); base=Vector((px,py,.885))+d*L*random.uniform(.2,.9)
    pts=[base,base+d*.03+s_*w*.7,base+d*.065+s_*w*.5-Vector((0,0,.006)),base+d*.095-Vector((0,0,.02)),base+d*.065-s_*w*.5-Vector((0,0,.006)),base+d*.03-s_*w*.7]
    b=len(vs); vs+=[tuple(p) for p in pts]; fs.append(tuple(range(b,b+6)))
add(mesh('leaves',vs,fs),FURN,LEAF,True)
# ---------------- outside: ground, fence, eave (for bounce and shade only)
OUT=[]
GR=mat('gr','#6f8f45',1); FE=mat('fe','#8a6a4c',1); BD=mat('bd','#c9cdd0',.9)
bx(OUT,-8,8,D+.25,D+6,-.25,-.15,GR); bx(OUT,-8,-.12,-1,D+.3,-.25,-.15,GR); bx(OUT,-8,8,D+1.85,D+1.95,-.15,1.7,FE)
bx(OUT,-.5,W+.5,D+.24,D+.84,2.62,2.72,BD); bx(OUT,-.7,-.1,-.2,D+.8,2.62,2.72,BD); bx(OUT,-9,-1.2,-1.5,1.3,-.1,3,BD); bx(OUT,-1.25,-.1,1.1,1.3,-.1,3,BD); bx(OUT,-1.25,-.1,-1.5,-1.4,-.1,3,BD); bx(OUT,-1.25,-.1,-1.5,1.3,2.7,2.8,BD); bx(OUT,-1.25,-.1,-1.5,1.3,-.1,0,OAKX)
# light
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.74,.85,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=2.6
def sun_dir(bearing,el): t=math.radians(157.35-bearing); e=math.radians(el); return Vector((math.cos(t)*math.cos(e),math.sin(t)*math.cos(e),math.sin(e)))
L=bpy.data.lights.new('sun','SUN'); L.energy=26; L.angle=math.radians(1.2); L.color=(1,.93,.82); lo=bpy.data.objects.new('sun',L); S.collection.objects.link(lo); lo.rotation_euler=sun_dir(92,34).to_track_quat('Z','Y').to_euler()
def area(x,y,z,sx,sy,e,rot,col=(1,1,1)):
    A=bpy.data.lights.new('a','AREA'); A.shape='RECTANGLE'; A.size=sx; A.size_y=sy; A.energy=e; A.color=col; o=bpy.data.objects.new('a',A); S.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=rot; o.visible_camera=False; return o
area((RW[0]+RW[1])/2,D+.2,1.5,1.45,1.15,20,(math.radians(-90),0,0),(.95,.975,1))
area(-.09,(SW[0]+SW[1])/2,1.8,.55,1.45,7,(0,math.radians(-90),0),(.95,.975,1))
area(W/2,D/2,H-.4,2.6,2.4,8,(0,0,0),(1,.95,.88)); area(W/2,D/2,.9,2.4,2.2,3,(math.pi,0,0),(1,.95,.88))
for x,y in((W-.2,BY-1.08),(W-.2,BY+1.08)):
    P=bpy.data.lights.new('p','POINT'); P.energy=3; P.color=(1,.8,.55); P.shadow_soft_size=.1; o=bpy.data.objects.new('p',P); S.collection.objects.link(o); o.location=(x,y,.86)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.max_bounces=8; S.cycles.diffuse_bounces=6
S.view_settings.view_transform='Filmic'; S.view_settings.look='Medium High Contrast' if False else 'None'; S.view_settings.exposure=0
area(-.65,0,2.6,.8,2,9,(0,0,0),(1,.96,.9))
# apply modifiers
C.view_layer.update(); dg=C.evaluated_depsgraph_get()
def join(objs,name):
    import bmesh
    out=bpy.data.meshes.new(name); mats=[]; V=[];F=[];MI=[];SM=[]
    for o in objs:
        e=o.evaluated_get(dg); m=e.to_mesh(); mw=o.matrix_world; b=len(V); V+=[tuple(mw@q.co) for q in m.vertices]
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
sh=join(SHELL,'SHELL'); fu=join(FURN,'FURN'); ou=join(OUT,'OUT')
for o in(sh,fu): print(o.name,len(o.data.vertices),len(o.data.polygons))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/room/room.blend')
