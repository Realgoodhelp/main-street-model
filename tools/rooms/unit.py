exec(open('/home/claude/room/lib.py').read())
r=math.radians
SAGE=mat('sage','#8d9c86',.95,.6,'#9dab96',130); SAGEH=mat('sageh','#96a48f',.9,.5,'#a3b09c',120); CORAL=mat('coral','#c8765a',.95,.6,'#d4876c',130)
SOFA=mat('sofa','#9aa3ad',.95,.6,'#a9b1ba',150); CAB=mat('cab','#f0eeea',.45); STONE=mat('stone','#f1efeb',.3,None,'#dedbd6',3.2,mix=.18); INOX=mat('inox','#b9bdc0',.35,None,'#c6cacd',4,(40,1,1)); BLACK=mat('black','#17191b',.25); WHITEC=mat('whitec','#fafaf8',.2)
MIRR=mat('mirr','#c3ced4',.1,None,'#dde4e7',.6); ORANGE=mat('orange','#d9822b',.5); SCREEN=mat('screen','#101317',.2)
def brick(name,c1,c2,mortar,w,h,off,msize,rot=0,noise_=None,plane='XY'):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.5; b.inputs['Specular IOR Level'].default_value=.2
    t=n.nodes.new('ShaderNodeTexCoord'); mp=n.nodes.new('ShaderNodeMapping'); k=n.nodes.new('ShaderNodeTexBrick')
    if plane=='XZ': mp.inputs['Rotation'].default_value=(math.radians(-90),0,0)
    elif plane=='YZ': mp.inputs['Rotation'].default_value=(math.radians(-90),0,math.radians(0)); 
    else: mp.inputs['Rotation'].default_value=(0,0,rot)
    k.offset=off; k.squash=1; k.inputs['Scale'].default_value=1; k.inputs['Mortar Size'].default_value=msize; k.inputs['Mortar Smooth'].default_value=.1; k.inputs['Brick Width'].default_value=w; k.inputs['Row Height'].default_value=h; k.inputs['Bias'].default_value=0
    k.inputs['Color1'].default_value=srgb(c1); k.inputs['Color2'].default_value=srgb(c2); k.inputs['Mortar'].default_value=srgb(mortar)
    src=t.outputs['Object']
    if plane=='YZ':
        sp=n.nodes.new('ShaderNodeSeparateXYZ'); cb=n.nodes.new('ShaderNodeCombineXYZ'); n.links.new(src,sp.inputs[0]); n.links.new(sp.outputs[1],cb.inputs[0]); n.links.new(sp.outputs[2],cb.inputs[1]); n.links.new(cb.outputs[0],k.inputs['Vector'])
    elif plane=='XZ':
        sp=n.nodes.new('ShaderNodeSeparateXYZ'); cb=n.nodes.new('ShaderNodeCombineXYZ'); n.links.new(src,sp.inputs[0]); n.links.new(sp.outputs[0],cb.inputs[0]); n.links.new(sp.outputs[2],cb.inputs[1]); n.links.new(cb.outputs[0],k.inputs['Vector'])
    else: n.links.new(src,mp.inputs[0]); n.links.new(mp.outputs[0],k.inputs['Vector'])
    out=k.outputs[0]
    if noise_:
        m2=n.nodes.new('ShaderNodeMapping'); m2.inputs['Scale'].default_value=noise_[0]; z=n.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=noise_[1]; z.inputs['Detail'].default_value=8
        n.links.new(t.outputs['Object'],m2.inputs[0]); n.links.new(m2.outputs[0],z.inputs['Vector']); mr=n.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=noise_[2]; mr.inputs['To Max'].default_value=1.06; n.links.new(z.outputs[0],mr.inputs[0])
        mx=n.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; n.links.new(out,mx.inputs[0]); n.links.new(mr.outputs[0],mx.inputs['Scale']); out=mx.outputs[0]
    n.links.new(out,b.inputs['Base Color']); return m
PLANK=brick('plank','#c79a68','#b48554','#7d5a38',1.22,.18,.37,.0012,math.radians(90),((14,1,1),3,.86))
FTILE=brick('ftile','#d3d2ce','#cbcac6','#a9a8a4',.6,.6,0,.003); STILE=brick('stile','#5d6369','#565c62','#3f4449',.3,.3,0,.003)
WTX=brick('wtx','#f2f1ee','#eeedea','#cfcdc8',.6,.3,0,.002,plane='XZ'); WTY=brick('wty','#f2f1ee','#eeedea','#cfcdc8',.6,.3,0,.002,plane='YZ'); SPL=brick('spl','#f3f2ef','#edece8','#cbc9c4',.2,.075,.5,.002,plane='XZ')
G={k:[] for k in('B1_SHELL','B1_FURN','LK_FLOOR','LK_SHELL','LK_KIT','LK_FURN','BATH','B2_SHELL','B2_FURN')}
def wall(g,ax,c,a0,a1,holes,face,m=None,z0=0,z1=H):
    """plane ax=c from a0..a1, faces +/- (face) direction; holes [(h0,h1,q0,q1)]"""
    m=m or WALL; A=sorted({a0,a1,*[min(max(v,a0),a1) for h in holes for v in h[:2]]}); Z=sorted({z0,z1,*[min(max(v,z0),z1) for h in holes for v in h[2:4]]})
    P=(lambda a,z:(c,a,z)) if ax=='x' else (lambda a,z:(a,c,z)); n=Vector((face,0,0)) if ax=='x' else Vector((0,face,0))
    for i in range(len(A)-1):
        for k in range(len(Z)-1):
            am,zm=(A[i]+A[i+1])/2,(Z[k]+Z[k+1])/2
            if A[i+1]-A[i]<1e-4 or Z[k+1]-Z[k]<1e-4 or any(h[0]<am<h[1] and h[2]<zm<h[3] for h in holes): continue
            quad(g,P(A[i],Z[k]),P(A[i+1],Z[k]),P(A[i+1],Z[k+1]),P(A[i],Z[k+1]),m,tuple(Vector(P(am,zm))+n))
def reveal(g,ax,c,h,d,sill=True,m=None):
    """reveal from the wall plane outwards by d (signed)"""
    a0,a1,z0,z1=h; P=(lambda a,z,o=0:(c+o,a,z)) if ax=='x' else (lambda a,z,o=0:(a,c+o,z)); ctr=P((a0+a1)/2,(z0+z1)/2,d/2); m=m or WALL
    if sill: quad(g,P(a0,z0),P(a1,z0),P(a1,z0,d),P(a0,z0,d),TRIM,ctr)
    quad(g,P(a0,z1),P(a1,z1),P(a1,z1,d),P(a0,z1,d),m,ctr)
    for a in(a0,a1): quad(g,P(a,z0),P(a,z1),P(a,z1,d),P(a,z0,d),m,ctr)
def bar(g,ax,c,face,a0,a1,z0,z1,t,m=None,bev=.003):
    lo,hi=(c,c+t) if face>0 else (c-t,c)
    return bx(g,lo,hi,a0,a1,z0,z1,m or TRIM,bev,2) if ax=='x' else bx(g,a0,a1,lo,hi,z0,z1,m or TRIM,bev,2)
def archi(g,ax,c,face,h,w=.05,door=False):
    a0,a1,z0,z1=h; bar(g,ax,c,face,a0-w,a1+w,z1,z1+w,.015)
    for p,q in((a0-w,a0),(a1,a1+w)): bar(g,ax,c,face,p,q,z0,z1,.0149)
    if not door: bar(g,ax,c,face,a0-w-.012,a1+w+.012,z0-.02,z0,.026); bar(g,ax,c,face,a0-w,a1+w,z0-.066,z0-.0201,.0149)
def skirt(g,ax,c,face,a0,a1): 
    if a1-a0>.02: bar(g,ax,c,face,a0,a1,.0,.067,.012,None,.004)
def cornice(g,x0,x1,y0,y1):
    for a in((x0,x0+.055,y0,y1),(x1-.055,x1,y0,y1),(x0+.055,x1-.055,y1-.055,y1),(x0+.055,x1-.055,y0,y0+.055)): bx(g,*a,H-.055,H-.0005,CEIL,.02,3)
def jamb(g,a0,a1,z=2.04):     # lining of an internal doorway in the 4.19-4.26 wall
    for p,q in((a0-.0005,a0+.02),(a1-.02,a1+.0005)): bx(g,4.184,4.266,p,q,0,z,TRIM)
    bx(g,4.184,4.266,a0+.02,a1-.02,z-.02,z,TRIM); 
def leaf(g,hy,sgn):           # door leaf open 90 deg into the room, x 4.285..5.155; face detail on side sgn
    y0,y1=(hy-.0365,hy) if sgn<0 else (hy,hy+.0365); bx(g,4.29,5.155,y0,y1,.01,2.03,DOORW,.003,2)
    for f,yy in((-1,y0),(1,y1)):
        for z0,z1 in((.2,.92),(1.06,1.86)):
            for x0,x1 in((4.41,4.68),(4.76,5.03)): bx(g,x0,x1,yy-.004,yy+.004,z0,z1,DOORW,.0035,2)
        bx(g,5.085,5.105,min(yy,yy+f*.045),max(yy,yy+f*.045),.99,1.01,STEEL,.004,2); bx(g,4.98,5.105,min(yy+f*.036,yy+f*.05),max(yy+f*.036,yy+f*.05),.992,1.008,STEEL,.005,2)
def rollx(g,ax,p0,p1,c,z,drop,s):   # rolled blind; s=+1 fabric falls on the + side of the roll
    rr=.022; seg=16; v=[];f=[]
    for a in(p0,p1):
        for i in range(seg):
            t=2*math.pi*i/seg; q=(c+rr*math.cos(t),z+rr*math.sin(t)); v.append((a,q[0],q[1]) if ax=='y' else (q[0],a,q[1]))
    f=[(i,(i+1)%seg,seg+(i+1)%seg,seg+i) for i in range(seg)]; add(mesh('r',v,f),g,BLIND,True); k=c+s*rr
    if ax=='y': bx(g,p0,p1,k-.0015,k+.0015,z-drop,z,BLIND); bx(g,p0,p1,k-.006,k+.006,z-drop-.022,z-drop,TRIM,.003,2)
    else: bx(g,k-.0015,k+.0015,p0,p1,z-drop,z,BLIND); bx(g,k-.006,k+.006,p0,p1,z-drop-.022,z-drop,TRIM,.003,2)
def robe(g,y,s,x0=4.91,x1=7.78):   # s: direction the room lies from the robe front
    bw=(x1-x0)/3; Y=lambda a,b:(min(y+s*a,y+s*b),max(y+s*a,y+s*b))
    for i in range(3):
        a=x0+i*bw-(.02 if i else 0); b=x0+(i+1)*bw+(.02 if i<2 else 0); d=-.022 if i==1 else -.055
        bx(g,a+.028,b-.028,*Y(d-.018,d),.045,2.07,DOORW)
        for p,q in((a,a+.028),(b-.028,b)): bx(g,p,q,*Y(d-.02,d+.01),.012,2.1,STEEL,.003,2)
        bx(g,a+.028,b-.028,*Y(d-.018,d+.008),.012,.045,STEEL); bx(g,a+.028,b-.028,*Y(d-.018,d+.008),2.07,2.09,STEEL)
    bx(g,x0,x1,*Y(-.078,.002),2.09,2.12,STEEL,.002,2); bx(g,x0,x1,*Y(-.078,0),0,.012,STEEL)
def fan(g,fx,fy):
    cyl(g,fx,fy,H-.05,H-.001,.07,TRIM); cyl(g,fx,fy,H-.26,H-.05,.013,TRIM); lathe(g,fx,fy,[(.05,H-.355),(.1,H-.34),(.11,H-.3),(.095,H-.265),(.03,H-.25)],TRIM)
    for k in range(4):
        o=bx(g,.1,.62,-.062,.062,-.004,.004,TRIM,.003,2); o.matrix_world=Matrix.Translation((fx,fy,H-.305))@Matrix.Rotation(r(22+90*k),4,'Z')@Matrix.Rotation(r(9),4,'X')
LAMP=mat('lamp','#fff8ec',.5,emit=3)
def dl(g,*pts):
    for x,y in pts: cyl(g,x,y,H-.006,H+.001,.045,TRIM); cyl(g,x,y,H-.0075,H-.005,.034,LAMP)
def plant(g,px,py,z,rad,hgt,n,pot=True,seed=1,lw=1):
    random.seed(seed)
    if pot: k=rad*.42; lathe(g,px,py,[(k*.66,z),(k*.8,z+k*.2),(k*.97,z+k*1.25),(k,z+k*1.5),(k*.9,z+k*1.5),(k*.85,z+k*1.3)],POT); cyl(g,px,py,z+k*1.1,z+k*1.32,k*.84,SOIL); z0=z+k*1.3
    else: z0=z
    vs=[];fs=[]
    for i in range(n):
        a=random.uniform(0,6.283); el=random.uniform(.2,1.5); L=random.uniform(.45,1); w=rad*random.uniform(.1,.17)*lw
        d=Vector((math.cos(a)*math.cos(el)*rad,math.sin(a)*math.cos(el)*rad,math.sin(el)*hgt)); base=Vector((px,py,z0))+d*L*random.uniform(.25,.8); u=d.normalized(); s_=u.cross(Vector((0,0,1))); s_=s_.normalized() if s_.length>.01 else Vector((1,0,0)); q=rad*.55
        pts=[base,base+u*q*.3+s_*w,base+u*q*.65+s_*w*.7-Vector((0,0,q*.05)),base+u*q-Vector((0,0,q*.2)),base+u*q*.65-s_*w*.7-Vector((0,0,q*.05)),base+u*q*.3-s_*w]
        b=len(vs); vs+=[tuple(p) for p in pts]; fs.append(tuple(range(b,b+6)))
    add(mesh('leaves',vs,fs),g,LEAF,True)
def pillow(g,cx,cy,cz,w,d,t,rx,ry,rz,m,seed=0):
    n=20; vs=[];fs=[]; idx={}
    for s in(1,-1):
        for j in range(n+1):
            for i in range(n+1):
                edge=i in(0,n) or j in(0,n)
                if s<0 and edge: idx[(s,i,j)]=idx[(1,i,j)]; continue
                u=-1+2*i/n; q=-1+2*j/n; e=max(0,(1-abs(u)**2.6))**.55*max(0,(1-abs(q)**2.6))**.55
                p1=1-.07*(abs(u)**3)*(1-abs(q)**2); p2=1-.07*(abs(q)**3)*(1-abs(u)**2)
                z=s*t/2*e*(1+.10*noise.noise(Vector((u*2.2+seed,q*2.2,s*3))))+.006*noise.noise(Vector((u*6+seed,q*6,2)))*e
                idx[(s,i,j)]=len(vs); vs.append((u*w/2*p2,q*d/2*p1,z))
    for j in range(n):
        for i in range(n):
            a,b,c,e=[idx[(1,i+p,j+q)] for p,q in((0,0),(1,0),(1,1),(0,1))]; fs.append((a,b,c,e))
            a,b,c,e=[idx[(-1,i+p,j+q)] for p,q in((0,0),(1,0),(1,1),(0,1))]; fs.append((a,e,c,b))
    o=add(mesh('pil',vs,fs),g,m,True); o.matrix_world=Matrix.Translation((cx,cy,cz))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X'); return o
def drape(g,X,BY,bands):
    """duvet over the mattress by cloth simulation; X = head wall"""
    nx,ny=84,96; x0,x1=X-2.45,X-.71; y0,y1=BY-1.1,BY+1.1
    v=[(x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny,.68+.006*noise.noise(Vector((i*.13,j*.13,1)))) for j in range(ny+1) for i in range(nx+1)]
    f=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx) if not (i<16 and min(j,ny-1-j)<14 and ((16-i)/16)**2+((14-min(j,ny-1-j))/14)**2>1)]
    dv=mesh('duvet',v,f); col=bx([],X-2.27,X-.1,BY-.79,BY+.79,.12,.612,None,.05,6); col.modifiers.new('c','COLLISION'); col.collision.thickness_outer=.012; col.collision.cloth_friction=30
    fl=bx([],X-5,X+1,BY-3,BY+3,-.2,.015,None); fl.modifiers.new('c','COLLISION'); c=dv.modifiers.new('cl','CLOTH'); st=c.settings; st.quality=8; st.mass=.35; st.tension_stiffness=12; st.compression_stiffness=12; st.bending_stiffness=1.6; st.air_damping=2; c.collision_settings.distance_min=.012; c.collision_settings.use_self_collision=False
    S.frame_start=1; S.frame_end=60
    for fr in range(1,61): S.frame_set(fr)
    me=bpy.data.meshes.new_from_object(dv.evaluated_get(C.evaluated_depsgraph_get())); dv.modifiers.clear(); dv.data=me
    for o in(col,fl): bpy.data.objects.remove(o)
    co=[p.co.copy() for p in dv.data.vertices]; no=[p.normal.copy() for p in dv.data.vertices]; sgn=1 if sum(q.z for q in no)>0 else -1; S.frame_set(1)
    for xa,xb,off,m in bands:
        keep=[q for q in f if all(xa<=v[k][0]<=xb for k in q)]; ids=sorted({k for q in keep for k in q}); mp={q:i for i,q in enumerate(ids)}
        o=mesh('band',[tuple(co[q]+no[q]*sgn*off) for q in ids],[tuple(mp[q] for q in p) for p in keep]); add(o,g,m,True); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.014; s.offset=1 if sgn>0 else -1
    bpy.data.objects.remove(dv)
def bed(g,X,BY,throw,head,rugspan,dy,tw=.22):
    bx(g,X-2.7,X-1.12,rugspan[0],rugspan[1],.001,.013,RUG,.005,2); n=7; w=(rugspan[1]-rugspan[0]-.4)/(n-1)
    for i in range(n): y=rugspan[0]+.2+i*w-.01; quad(g,(X-2.62,y,.0137),(X-1.17,y,.0137),(X-1.17,y+.02,.0137),(X-2.62,y+.02,.0137),RUGL,(X-2,y,1))
    for i in range(8): a=BY-.86+1.72*i/8; bx(g,X-.095,X-.018,a+.001,a+.214,.12,1.16,head,.022,4)
    bx(g,X-2.24,X-.1,BY-.775,BY+.775,.12,.34,LINEN,.02,4); bx(g,X-2.25,X-.1,BY-.78,BY+.78,.345,.6,SHEET,.05,6)
    for x in(X-2.15,X-.27):
        for y in(BY-.68,BY+.68): cyl(g,x,y,.001,.12,.022,OAKZ,.028,14)
    drape(g,X,BY,[(X-9,X+9,0,LINEN),(X-1.07,X-.7,.017,SHEET),(X-2.17,X-1.64,.017,throw)])
    for sy in(-1,1):
        pillow(g,X-.37,BY+sy*.38,.73,.48,.7,.17,0,r(-28),r(1.5*sy),SHEET,sy); pillow(g,X-.52,BY+sy*.37,.775,.46,.66,.16,0,r(-50),r(-3*sy),LINEN,sy+5); pillow(g,X-.67,BY+sy*.33,.79,.44,.46,.15,0,r(-60),r(4*sy),throw,sy+9)
    pillow(g,X-.81,BY+.02,.745,.28,.46,.13,0,r(-58),r(2),BEIGE,20)
    for k,yc in enumerate((BY-dy,BY+dy)):
        a,b=yc-tw,yc+tw; X0,X1=X-.45,X-.02
        bx(g,X0,X1,a,b,.5,.522,OAKY,.004,2); bx(g,X0,X1,a,b,.3,.318,OAKY,.003,2)
        for q in(a,b-.018): bx(g,X0,X1,q,q+.018,.318,.5,OAKX,.002,2)
        bx(g,X1-.012,X1,a+.018,b-.018,.318,.5,OAKY); bx(g,X0+.006,X0+.024,a+.02,b-.02,.322,.496,OAKY,.003,2); bx(g,X0-.012,X0+.006,yc-.05,yc+.05,.405,.415,BRASS,.003,2)
        for x in(X0+.03,X1-.03):
            for y in(a+.03,b-.03): cyl(g,x,y,.001,.3,.011,OAKZ,.016,14)
        lx,ly=X-.2,yc+.03*(1 if k else -1); lathe(g,lx,ly,[(.055,.522),(.06,.53),(.045,.55),(.022,.575),(.02,.6)],POT)
        lathe(g,lx,ly,[(.001+.105*math.sin(math.pi*i/14),.70-.105*math.cos(math.pi*i/14)) for i in range(15)],SHADE)
        P=bpy.data.lights.new('p','POINT'); P.energy=2.5; P.color=(1,.8,.55); P.shadow_soft_size=.1; o=bpy.data.objects.new('p',P); S.collection.objects.link(o); o.location=(lx-.02,ly,.86)
    yb=BY+dy-.13; bx(g,X-.42,X-.28,yb,yb+.17,.5225,.545,head,.002,2); bx(g,X-.415,X-.285,yb+.01,yb+.16,.5452,.562,PAPER,.002,2)
def frame_print(g,x,y,z,rz,m=None):
    fo=[bx(g,-.15,.15,-.01,.01,0,.38,OAKX,.003,2),bx(g,-.132,.132,-.0125,-.0101,.018,.362,PAPER),bx(g,-.09,.09,-.0145,-.0126,.075,.305,m or ART)]
    for o in fo: o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(r(-11),4,'X')
def room(g,x0,x1,y0,y1,fl):
    c=((x0+x1)/2,(y0+y1)/2,1.3)
    if fl: quad(g,(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),fl,c)
    quad(g,(x0,y0,H),(x1,y0,H),(x1,y1,H),(x0,y1,H),CEIL,c)
XH,XW,XE=4.19,4.26,7.83
D_B2,D_L1,D_BA,D_L2,D_B1=(2.158,3.03),(3.224,3.646),(4.768,5.64),(5.834,6.256),(6.45,7.322)
# ================= bedroom 1
g=G['B1_SHELL']; y0,y1=6.38,9.657; RW=(5.295,6.795,.9,2.1); SW=(7.9,9.41,1.5,2.1)
room(g,XW,XE,y0,y1,CARPET); wall(g,'y',y1,XW,XE,[RW],-1); reveal(g,'y',y1,RW,.235); archi(g,'y',y1,-1,RW)
wall(g,'x',XW,y0,y1,[(*D_B1,0,2.04),SW],1); reveal(g,'x',XW,SW,-.1); archi(g,'x',XW,1,SW); archi(g,'x',XW,1,(*D_B1,0,2.04),.063,True)
wall(g,'x',XE,y0,y1,[],-1); wall(g,'y',y0,XW,XE,[(4.91,7.78,0,2.12)],1); jamb(g,*D_B1); robe(g,y0,1)
skirt(g,'x',XW,1,D_B1[1]+.065,y1); skirt(g,'y',y1,-1,XW+.013,XE-.013); skirt(g,'x',XE,-1,y0,y1); cornice(g,XW,XE,y0,y1)
rollx(g,'y',RW[0]+.02,RW[1]-.02,y1+.06,RW[3]-.03,.2,-1); leaf(g,6.462,-1) if False else leaf(g,6.4305,1); fan(g,6.045,8.04); dl(g,(5.06,7.23),(7.06,7.23),(5.06,8.83),(7.06,8.83))
g=G['B1_FURN']; bed(g,XE,7.938,NAVY,NAVYH,(6.8,8.98),1.05)
cx0,cx1,cy0,cy1=4.29,5.06,y1-.55,y1-.03
bx(g,cx0-.01,cx1+.01,cy0-.012,cy1,.76,.785,OAKX,.004,2); bx(g,cx0,cx1,cy0,cy1,.14,.76,OAKX,.003,2)
for i in range(3): z=.155+i*.2; bx(g,cx0+.012,cx1-.012,cy0-.014,cy0-.0005,z,z+.19,OAKX,.003,2); bx(g,(cx0+cx1)/2-.07,(cx0+cx1)/2+.07,cy0-.026,cy0-.0145,z+.13,z+.14,BRASS,.003,2)
for x in(cx0+.05,cx1-.05):
    for y in(cy0+.05,cy1-.05): cyl(g,x,y,.001,.14,.014,OAKZ,.02,14)
frame_print(g,4.5,y1-.13,.786,0); plant(g,4.88,y1-.28,.785,.2,.26,120)
# ================= bedroom 2
g=G['B2_SHELL']; y0,y1=.243,3.10; FW=(4.695,7.395,1.8,2.25)
room(g,XW,XE,y0,y1,CARPET); wall(g,'y',y0,XW,XE,[FW],1); reveal(g,'y',y0,FW,-.24); archi(g,'y',y0,1,FW)
wall(g,'x',XW,y0,y1,[(*D_B2,0,2.04)],1); archi(g,'x',XW,1,(*D_B2,0,2.04),.063,True); jamb(g,*D_B2)
wall(g,'x',XE,y0,y1,[],-1); wall(g,'y',y1,XW,XE,[(4.91,7.78,0,2.12)],-1); robe(g,y1,-1)
skirt(g,'x',XW,1,y0,D_B2[0]-.065); skirt(g,'y',y0,1,XW+.013,XE-.013); skirt(g,'x',XE,-1,y0,y1); cornice(g,XW,XE,y0,y1); leaf(g,3.0495,-1); fan(g,6.045,1.6); dl(g,(5.06,.85),(7.06,.85),(5.06,2.45),(7.06,2.45))
g=G['B2_FURN']; bed(g,XE,1.5,SAGE,SAGEH,(.42,2.6),.985,.2)
bx(g,4.28,4.64,.30,1.29,.73,.755,OAKY,.004,2); bx(g,4.29,4.63,.32,1.27,.6,.73,OAKY,.003,2)
for y in(.33,.80): bx(g,4.628,4.644,y,y+.455,.608,.722,OAKY,.003,2); bx(g,4.6445,4.655,y+.18,y+.28,.66,.67,BRASS,.003,2)
for x in(4.31,4.61):
    for y in(.34,1.25): cyl(g,x,y,.001,.6,.013,OAKZ,.02,14)
plant(g,4.46,1.1,.755,.18,.24,110,seed=5); frame_print(g,4.40,.55,.756,r(90)); bx(g,4.4,4.58,.66,.9,.7555,.775,SAGEH,.002,2)
# ================= living, meals, kitchen
g=G['LK_SHELL']; x0,x1,y0,y1=.243,XH,.243,7.257; W1=(2.185,3.985,.75,2.25); W2=(5.995,6.595,.75,2.25); FL=(1.005,3.705,1.8,2.25); ED=(.176,1.056,0,2.1); RD=(3.229,4.099,0,2.1)
room(g,x0,x1,y0,y1,None); quad(G['LK_FLOOR'],(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),PLANK,(2,3,1))
for d in(D_B2,D_BA,D_B1): quad(G['LK_FLOOR'],(XH,d[0],0),(XW,d[0],0),(XW,d[1],0),(XH,d[1],0),PLANK,(4.2,d[0],1))
quad(G['LK_FLOOR'],(0,.18,0),(x0,.18,0),(x0,1.056,0),(0,1.056,0),PLANK,(0,.6,1)); quad(G['LK_FLOOR'],(3.229,y1,0),(4.099,y1,0),(4.099,7.5,0),(3.229,7.5,0),PLANK,(3.6,7.3,1))
wall(g,'x',x0,y0,y1,[(y0,1.056,0,2.1),W1,W2],1)
for w in(W1,W2): reveal(g,'x',x0,w,-.24); archi(g,'x',x0,1,w)
quad(g,(x0,y0,2.1),(x0,1.056,2.1),(.0,1.056,2.1),(.0,y0,2.1),TRIM,(.1,.6,1)); quad(g,(x0,1.056,0),(x0,1.056,2.1),(0,1.056,2.1),(0,1.056,0),TRIM,(.1,.6,1)); quad(g,(x0,.176,0),(x0,.176,2.1),(0,.176,2.1),(0,.176,0),TRIM,(.1,.6,1)); quad(g,(x0-.001,.176,0),(x0-.001,.243,0),(x0-.001,.243,2.1),(x0-.001,.176,2.1),TRIM,(-1,.2,1))
bar(g,'x',x0,1,1.056,1.119,0,2.1,.015); bar(g,'x',x0,1,y0,1.119,2.1,2.163,.015)
wall(g,'y',y0,x0,x1,[FL],1); reveal(g,'y',y0,FL,-.24); archi(g,'y',y0,1,FL)
wall(g,'y',y1,x0,x1,[RD],-1); reveal(g,'y',y1,RD,.24,False,TRIM); archi(g,'y',y1,-1,RD,.05,True)
wall(g,'x',x1,y0,y1,[(*d,0,2.04) for d in(D_B2,D_L1,D_BA,D_L2,D_B1)],-1)
for d in(D_B2,D_L1,D_BA,D_L2): archi(g,'x',x1,-1,(*d,0,2.04),.063,True)
bar(g,'x',x1,-1,D_B1[0]-.063,D_B1[0],0,2.04,.015); bar(g,'x',x1,-1,D_B1[0]-.063,y1,2.04,2.103,.015)
for d in(D_L1,D_L2): bx(g,4.2,4.235,d[0]+.003,d[1]-.003,.01,2.035,DOORW,.003,2); bx(g,4.196,4.2005,d[0]+.07,d[1]-.07,.2,.92,DOORW,.003,2); bx(g,4.196,4.2005,d[0]+.07,d[1]-.07,1.06,1.86,DOORW,.003,2); bx(g,4.165,4.1955,d[1]-.06,d[1]-.045,.93,1.07,STEEL,.004,2)
for a,b in((y0,D_B2[0]-.065),(D_B2[1]+.065,D_L1[0]-.065),(D_L1[1]+.065,D_BA[0]-.065),(D_BA[1]+.065,D_L2[0]-.065),(D_L2[1]+.065,D_B1[0]-.065)): skirt(g,'x',x1,-1,a,b)
skirt(g,'x',x0,1,1.121,4.99); skirt(g,'x',x0,1,5.83,6.64); skirt(g,'y',y0,1,x0+.013,x1-.013); cornice(g,x0,x1,y0,y1)
rollx(g,'x',W1[0]+.02,W1[1]-.02,x0-.07,W1[3]-.03,.22,1); rollx(g,'x',W2[0]+.02,W2[1]-.02,x0-.07,W2[3]-.03,.22,1)
fan(g,2.3,1.55); dl(g,(1.1,1.0),(3.4,1.0),(1.1,2.6),(3.4,2.6),(1.5,3.5),(1.0,5.0),(2.2,5.0),(3.6,4.4),(3.6,6.0),(1.0,6.25),(2.2,6.25))
bx(g,x0+.0005,x0+.012,1.13,1.2,1.05,1.17,TRIM,.003,2)
# kitchen
g=G['LK_KIT']; T0,T1=.88,.915
def doors(xs,y,s,z0,z1,handle='top'):
    for a,b in zip(xs[:-1],xs[1:]):
        yy=(min(y,y+s*.018),max(y,y+s*.018)); bx(g,a+.0015,b-.0015,*yy,z0+.0015,z1-.0015,CAB,.002,2); zz=z1-.05 if handle=='top' else z0+.04
        h=(min(y+s*.0185,y+s*.036),max(y+s*.0185,y+s*.036)); bx(g,(a+b)/2-.08,(a+b)/2+.08,*h,zz,zz+.01,DARK,.003,2)
ix0,ix1,iy0,iy1=x0,3.09,5.01,5.81; sx0,sx1,sy0,sy1=.42,.94,5.36,5.72
gx,gy=(ix0,sx0,sx1,ix1),(iy0,sy0,sy1,iy1); v=[(x,y,z) for z in(T0,T1) for y in gy for x in gx]; vi=lambda i,j,k:k*16+j*4+i; f=[]
for i in range(3):
    for j in range(3):
        if (i,j)!=(1,1): f+=[(vi(i,j,1),vi(i+1,j,1),vi(i+1,j+1,1),vi(i,j+1,1)),(vi(i,j,0),vi(i,j+1,0),vi(i+1,j+1,0),vi(i+1,j,0))]
for i in range(3): f+=[(vi(i,0,0),vi(i+1,0,0),vi(i+1,0,1),vi(i,0,1)),(vi(i+1,3,0),vi(i,3,0),vi(i,3,1),vi(i+1,3,1)),(vi(0,i+1,0),vi(0,i,0),vi(0,i,1),vi(0,i+1,1)),(vi(3,i,0),vi(3,i+1,0),vi(3,i+1,1),vi(3,i,1))]
f+=[(vi(2,1,0),vi(1,1,0),vi(1,1,1),vi(2,1,1)),(vi(1,2,0),vi(2,2,0),vi(2,2,1),vi(1,2,1)),(vi(1,1,0),vi(1,2,0),vi(1,2,1),vi(1,1,1)),(vi(2,2,0),vi(2,1,0),vi(2,1,1),vi(2,2,1))]
add(mesh('top',v,f),g,STONE)
sc=((sx0+sx1)/2,(sy0+sy1)/2,.85)
for q in(((sx0,sy0,.7),(sx1,sy0,.7),(sx1,sy1,.7),(sx0,sy1,.7)),((sx0,sy0,.7),(sx0,sy1,.7),(sx0,sy1,T0+.002),(sx0,sy0,T0+.002)),((sx1,sy0,.7),(sx1,sy1,.7),(sx1,sy1,T0+.002),(sx1,sy0,T0+.002)),((sx0,sy0,.7),(sx1,sy0,.7),(sx1,sy0,T0+.002),(sx0,sy0,T0+.002)),((sx0,sy1,.7),(sx1,sy1,.7),(sx1,sy1,T0+.002),(sx0,sy1,T0+.002))): quad(g,*q,INOX,sc)
cyl(g,sc[0],sc[1],.7005,.703,.04,STEEL)
bx(g,.99,2.79,5.31,5.79,.12,T0-.0005,CAB); bx(g,ix0,.9899,5.31,5.79,.12,.69,CAB); bx(g,ix0,.9899,5.31,5.33,.6901,T0-.0005,CAB); bx(g,ix0,.9899,5.77,5.79,.6901,T0-.0005,CAB); bx(g,ix0,2.79,5.33,5.74,0,.12,DARK); bx(g,2.79,2.81,5.02,5.8,0,T0-.0005,CAB,.002,2); doors([ix0,.69,1.19],5.79,1,.12,T0); doors([1.79,2.29,2.79],5.79,1,.12,T0)
bx(g,1.1915,1.7885,5.7905,5.81,.12,T0-.002,INOX,.003,2); bx(g,1.25,1.73,5.8105,5.83,.8,.812,STEEL,.004,2)
tx,ty=sc[0],5.3; cyl(g,tx,ty,T1,T1+.02,.026,STEEL); cyl(g,tx,ty,T1+.02,T1+.27,.012,STEEL)
for i in range(9): a0=math.pi*i/9; a1=math.pi*(i+1)/9; p=lambda t:Vector((tx,ty+.08-.08*math.cos(t),T1+.27+.08*math.sin(t))); A_,B_=p(a0),p(a1); o=cyl(g,0,0,0,(B_-A_).length+.003,.012,STEEL,None,16); o.matrix_world=Matrix.Translation(A_)@(B_-A_).to_track_quat('Z','Y').to_matrix().to_4x4()
cyl(g,tx,ty+.16,T1+.21,T1+.27,.012,STEEL); o=bx(g,tx+.012,tx+.075,ty-.006,ty+.006,T1+.05,T1+.062,STEEL,.004,2)
bx(g,1.74,2.12,5.33,5.6,T1+.0005,T1+.02,OAKX,.006,3)
for i,(a,b,m) in enumerate(((1.86,5.46,ORANGE),(1.95,5.5,CORAL),(1.93,5.42,ORANGE))): lathe(g,a,b,[(.001+.036*math.sin(math.pi*k/10),T1+.056-.036*math.cos(math.pi*k/10)) for k in range(11)],m,20)
plant(g,2.72,5.36,T1+.0005,.17,.2,120,seed=9,lw=1.2)
ry=6.657
bx(g,x0,.69,ry,y1-.002,.12,2.4,CAB); bx(g,x0,.69,ry+.05,y1-.002,0,.12,DARK); doors([x0,.69],ry,-1,.12,1.3); doors([x0,.69],ry,-1,1.3,2.4,'bot')
bx(g,.69,2.09,ry+.02,y1-.002,.12,T0-.0005,CAB); bx(g,.69,2.09,ry+.05,y1-.002,0,.12,DARK); bx(g,.69,2.09,ry-.02,y1-.002,T0,T1,STONE,.003,2)
doors([.69,1.11],ry+.02,-1,.12,T0); doors([1.71,2.09],ry+.02,-1,.12,.40); doors([1.71,2.09],ry+.02,-1,.40,.65); doors([1.71,2.09],ry+.02,-1,.65,T0)
bx(g,1.1115,1.7085,ry,ry+.0195,.13,.72,BLACK,.004,2); bx(g,1.1115,1.7085,ry,ry+.0195,.722,T0-.002,INOX,.003,2); bx(g,1.17,1.65,ry-.03,ry-.012,.66,.675,STEEL,.005,2)
for a in(1.2,1.3,1.52,1.62): o=cyl(g,0,0,0,.02,.016,STEEL,None,16); o.matrix_world=Matrix.Translation((a,ry-.0002,.8))@Matrix.Rotation(r(90),4,'X')
bx(g,1.12,1.70,6.74,7.2,T1+.0005,T1+.007,BLACK,.003,2)
for a,b,q in((1.27,6.86,.075),(1.55,6.86,.09),(1.27,7.07,.09),(1.55,7.07,.075)): cyl(g,a,b,T1+.0071,T1+.0078,q,DARK)
quad(g,(.69,y1-.004,T1),(2.09,y1-.004,T1),(2.09,y1-.004,1.5),(.69,y1-.004,1.5),SPL,(1.4,6,1.2))
oy=6.93
for a,b in((.69,1.11),(1.71,2.09)): bx(g,a,b,oy,y1-.002,1.5,2.4,CAB); doors([a,b],oy,-1,1.5,2.4,'bot')
bx(g,1.11,1.71,oy,y1-.002,1.6,2.4,CAB); doors([1.11,1.41,1.71],oy,-1,1.66,2.4,'bot'); bx(g,1.115,1.705,oy-.03,y1-.01,1.555,1.6,INOX,.003,2)
for a,b in((2.09,2.11),(3.07,3.09)): bx(g,a,b,ry-.02,y1-.002,0,2.4,CAB,.002,2)
bx(g,2.11,3.07,ry+.05,y1-.002,1.86,2.4,CAB); doors([2.11,2.59,3.07],ry+.05,-1,1.86,2.4,'bot')
fx0,fx1=2.18,3.0; bx(g,fx0,fx1,6.6,7.22,.03,1.78,INOX,.008,3); bx(g,fx0,fx1,6.545,6.597,.04,.62,INOX,.008,3); bx(g,fx0,(fx0+fx1)/2-.002,6.545,6.597,.63,1.78,INOX,.008,3); bx(g,(fx0+fx1)/2+.002,fx1,6.545,6.597,.63,1.78,INOX,.008,3)
for a in((fx0+fx1)/2-.045,(fx0+fx1)/2+.03): bx(g,a,a+.015,6.51,6.53,.85,1.5,STEEL,.005,2)
bx(g,fx0+.1,fx1-.1,6.51,6.53,.52,.535,STEEL,.005,2)
lathe(g,.84,6.95,[(.045,T1+.0005),(.05,T1+.01),(.05,T1+.16),(.045,T1+.17)],WHITEC); lathe(g,1.95,7.02,[(.05,T1+.0005),(.06,T1+.02),(.06,T1+.13),(.03,T1+.17),(.012,T1+.19)],OAKZ)
# living + meals furniture
g=G['LK_FURN']
bx(g,1.46,3.12,.32,2.3,.001,.013,RUG,.005,2)
for i in range(8): y=.5+i*.226; quad(g,(1.54,y,.0137),(3.04,y,.0137),(3.04,y+.02,.0137),(1.54,y+.02,.0137),RUGL,(2,y,1))
# sofa against the bedroom wall, facing the TV
sx=4.165; a,b=.30,2.06
bx(g,sx-.86,sx-.02,a+.02,b-.02,.115,.30,SOFA,.02,4); bx(g,sx-.2,sx,a+.012,b-.012,.28,.80,SOFA,.05,5)
for p,q in((a,a+.15),(b-.15,b)): bx(g,sx-.88,sx-.01,p,q,.13,.60,SOFA,.05,5)
for p,q in((a+.155,(a+b)/2-.003),((a+b)/2+.003,b-.155)):
    bx(g,sx-.9,sx-.2,p,q,.30,.46,SOFA,.045,5); o=bx(g,-.085,.085,p,q,-.21,.21,SOFA,.06,5); o.matrix_world=Matrix.Translation((sx-.27,0,.66))@Matrix.Rotation(r(-12),4,'Y')
for x in(sx-.8,sx-.08):
    for y in(a+.08,b-.08): cyl(g,x,y,.001,.12,.018,OAKZ,.022,14)
pillow(g,sx-.47,1.72,.64,.42,.44,.14,0,r(-66),r(10),BEIGE,31); pillow(g,sx-.46,.64,.63,.40,.42,.14,0,r(-64),r(-12),CORAL,37)
# coffee table
cyl(g,2.449,1.2,.36,.39,.42,OAKX,None,56)
for k in range(3): t=r(30+120*k); o=cyl(g,0,0,0,.37,.016,OAKZ,.022,14); o.matrix_world=Matrix.Translation((2.449+.33*math.cos(t),1.2+.33*math.sin(t),.001))@Matrix.Rotation(r(9),4,Vector((-math.sin(t),math.cos(t),0)))@Matrix.Rotation(r(-18),4,Vector((-math.sin(t),math.cos(t),0)))
bx(g,2.27,2.47,1.09,1.34,.3905,.41,NAVYH,.002,2); bx(g,2.28,2.46,1.1,1.33,.4102,.425,PAPER,.002,2); plant(g,2.6,1.33,.3905,.13,.15,90,seed=12)
# TV unit
bx(g,.275,.635,1.17,2.35,.42,.445,OAKY,.004,2); bx(g,.275,.625,1.18,2.34,.16,.42,OAKY,.003,2)
for i in range(3): y=1.19+i*.382; bx(g,.6255,.64,y,y+.376,.17,.41,OAKY,.003,2); bx(g,.6405,.65,y+.14,y+.236,.375,.385,BRASS,.003,2)
for x in(.32,.58):
    for y in(1.25,2.27): cyl(g,x,y,.001,.16,.014,OAKZ,.02,14)
bx(g,.37,.4,1.2,2.32,.52,1.15,BLACK,.006,3); quad(g,(.4008,1.212,.532),(.4008,2.308,.532),(.4008,2.308,1.138),(.4008,1.212,1.138),SCREEN,(2,1.7,.8)); bx(g,.32,.46,1.55,1.97,.4455,.455,BLACK,.003,2); bx(g,.36,.385,1.7,1.82,.455,.53,BLACK)
# big plant by the window
plant(g,.56,2.74,.001,.38,.95,230,seed=21,lw=1.3)
# dining
tx0,tx1,ty0,ty1=.953,2.213,3.10,3.877; bx(g,tx0,tx1,ty0,ty1,.715,.745,OAKX,.012,4); bx(g,tx0+.09,tx1-.09,ty0+.08,ty1-.08,.65,.7149,OAKX)
for x in(tx0+.09,tx1-.09):
    for y in(ty0+.08,ty1-.08): cyl(g,x,y,.001,.7149,.02,OAKZ,.032,18)
def chair(cx,cy,s):   # s=+1: back on the +y side
    bx(g,cx-.215,cx+.215,cy-.21,cy+.21,.43,.475,BEIGE,.02,4); bx(g,cx-.21,cx+.21,cy-.2,cy+.2,.405,.4299,OAKX,.004,2)
    for x in(cx-.185,cx+.185):
        cyl(g,x,cy-s*.175,.001,.405,.013,OAKZ,.018,14); cyl(g,x,cy+s*.185,.001,.80,.013,OAKZ,.017,14)
    bx(g,cx-.21,cx+.21,min(cy+s*.165,cy+s*.2),max(cy+s*.165,cy+s*.2),.60,.82,BEIGE,.015,4)
for cx in(1.27,1.90): chair(cx,ty1+.10,1); chair(cx,ty0-.10,-1)
for cx in(1.27,1.90):
    for y in(ty0+.18,ty1-.18): lathe(g,cx,y,[(.07,.7455),(.075,.748),(.115,.757),(.118,.76),(.11,.7595),(.07,.752)],WHITEC,32)
plant(g,1.583,3.49,.7455,.16,.18,110,seed=15,lw=1.2)
for cx in(1.583,2.27):
    cyl(g,cx,4.72,.64,.69,.165,BEIGE,None,40); cyl(g,cx,4.72,.62,.6399,.15,OAKX,None,40)
    for k in range(4): t=r(45+90*k); cyl(g,cx+.13*math.cos(t),4.72+.13*math.sin(t),.001,.62,.014,OAKZ,.016,14)
    for q in((-.09,.09,-.1,-.085),(-.09,.09,.085,.1)): bx(g,cx+q[0],cx+q[1],4.72+q[2],4.72+q[3],.2,.215,OAKX,.004,2)
o=[bx(g,-.4,.4,-.012,.012,-.28,.28,OAKX,.003,2),bx(g,-.375,.375,-.0145,-.0121,-.255,.255,PAPER),bx(g,-.3,.3,-.0165,-.0146,-.18,.18,ART)]
for q in o: q.matrix_world=Matrix.Translation((XH-.016,1.18,1.55))@Matrix.Rotation(r(-90),4,'Z')
# ================= bathroom
g=G['BATH']; y0,y1=3.77,5.71; SX=6.93
quad(g,(XW,y0,0),(SX,y0,0),(SX,y1,0),(XW,y1,0),FTILE,(5,4.5,1)); quad(g,(SX,y0,.0),(XE,y0,.0),(XE,y1,.0),(SX,y1,.0),STILE,(7,4.5,1)); quad(g,(XW,y0,H),(XE,y0,H),(XE,y1,H),(XW,y1,H),CEIL,(5,4.5,1))
wall(g,'x',XW,y0,y1,[(*D_BA,0,2.04)],1); archi(g,'x',XW,1,(D_BA[0],D_BA[1],0,2.04),.063,True); jamb(g,*D_BA)
for y,s in((y0,1),(y1,-1)): wall(g,'y',y,XW,SX,[],s); wall(g,'y',y,SX,XE,[],s,WTX,0,2.1); wall(g,'y',y,SX,XE,[],s,None,2.1,H)
wall(g,'x',XE,y0,y1,[],-1,WTY,0,2.1); wall(g,'x',XE,y0,y1,[],-1,None,2.1,H); cornice(g,XW,XE,y0,y1)
for y,s in((y0,1),(y1,-1)): bar(g,'y',y,s,XW+.07 if s<0 else 5.89,SX,0,.1,.01,FTILE)
leaf(g,5.6595,-1); dl(g,(5.0,4.9),(6.3,4.7),(7.38,4.74))
# laundry bench + washer
bx(g,XW,5.88,y0,4.37,T0,T1,STONE,.003,2); bx(g,4.9,5.86,y0+.002,4.33,.12,T0-.0005,CAB); bx(g,4.9,5.86,y0+.002,4.28,0,.12,DARK); doors([4.9,5.38,5.86],4.33,1,.12,T0)
bx(g,4.285,4.88,y0+.03,4.36,.02,.85,WHITEC,.01,3); o=cyl(g,0,0,0,.02,.18,STEEL,None,40); o.matrix_world=Matrix.Translation((4.58,4.3602,.43))@Matrix.Rotation(r(-90),4,'X'); o=cyl(g,0,0,0,.008,.145,BLACK,None,40); o.matrix_world=Matrix.Translation((4.58,4.3805,.43))@Matrix.Rotation(r(-90),4,'X'); bx(g,4.31,4.86,4.3602,4.366,.74,.83,INOX,.002,2)
bx(g,XW+.0005,5.88,y0+.0005,y0+.008,T1,1.35,CAB); bx(g,5.1,5.42,3.85,4.1,T1+.0005,T1+.05,SHEET,.018,4); bx(g,5.11,5.41,3.86,4.09,T1+.0505,T1+.1,SAGEH,.018,4)
# vanity, basin, mirror
vx0,vx1=5.29,5.95; bx(g,vx0,vx1,5.25,y1-.002,.32,.80,CAB,.002,2); doors([vx0,(vx0+vx1)/2,vx1],5.25,-1,.32,.80); bx(g,vx0-.005,vx1+.005,5.235,y1-.002,.80,.83,STONE,.004,2)
vc=((vx0+vx1)/2,5.45); lathe(g,*vc,[(.12,.8305),(.185,.86),(.2,.94),(.195,.945),(.175,.88),(.1,.85),(.001,.848)],WHITEC,48); cyl(g,vc[0],5.66,.83,1.0,.014,STEEL); bx(g,vc[0]-.011,vc[0]+.011,5.53,5.66,.985,1.005,STEEL,.006,3)
bx(g,vx0+.02,vx1-.02,y1-.02,y1-.004,1.12,1.95,MIRR,.002,2); plant(g,vx0+.08,5.6,.8305,.09,.12,60,seed=33)
# toilet
wx=6.42; bx(g,wx-.19,wx+.19,5.53,y1-.002,.40,.80,WHITEC,.03,4); bx(g,wx-.195,wx+.195,5.525,y1-.001,.8,.825,WHITEC,.008,3); cyl(g,wx,5.62,.825,.83,.03,STEEL)
def oval(z,a,b,cy): return [(wx+a*math.cos(2*math.pi*i/40),cy+b*math.sin(2*math.pi*i/40),z) for i in range(40)]
rings=[oval(0,.13,.2,5.4),oval(.15,.13,.2,5.4),oval(.33,.175,.25,5.31),oval(.40,.185,.265,5.29),oval(.43,.187,.268,5.288),oval(.445,.175,.255,5.288)]; v=[p for q in rings for p in q]; f=[(k*40+i,k*40+(i+1)%40,(k+1)*40+(i+1)%40,(k+1)*40+i) for k in range(5) for i in range(40)]+[tuple(range(200,240))]; add(mesh('wc',v,f),g,WHITEC,True)
bx(g,wx-.125,wx+.125,5.5,5.56,0,.4,WHITEC,.02,3)
# shower: hob-free screen channel, rail, rose; towel rail
bx(g,SX-.012,SX+.012,y0,4.78,0,.012,STEEL); bx(g,SX-.012,SX+.012,y0+.0005,y0+.02,.012,2.0,STEEL); bx(g,SX-.01,SX+.01,y0+.02,4.78,1.985,2.0,STEEL)
xs=XE-.05; cyl(g,xs,4.35,1.05,1.95,.01,STEEL); bx(g,xs-.12,xs+.045,4.335,4.365,1.86,1.885,STEEL,.008,3); lathe(g,xs-.13,4.35,[(.05,1.835),(.055,1.84),(.05,1.855),(.012,1.88)],STEEL,28); bx(g,xs+.01,xs+.048,4.28,4.42,1.0,1.05,STEEL,.01,3); bx(g,XE-.1,XE-.002,3.80,4.02,1.15,1.165,STEEL,.003,2); lathe(g,XE-.05,3.88,[(.025,1.1655),(.026,1.3),(.012,1.33)],SAGEH,20)
for z in(1.15,): bx(g,6.12,6.8,y0+.05,y0+.065,z,z+.015,STEEL,.006,3); bx(g,6.25,6.65,y0+.044,y0+.071,.62,z+.02,SHEET,.008,3)
quad(g,(7.38-.05,4.69,.0012),(7.38+.05,4.69,.0012),(7.38+.05,4.79,.0012),(7.38-.05,4.79,.0012),STEEL,(7.3,4.7,1))
# ================= outside, blockers
OUT=[]; GR=mat('gr','#6f8f45',1); FE=mat('fe','#8a6a4c',1); BD=mat('bd','#c9cdd0',.9); CO=mat('co','#b4b2ac',.9)
bx(OUT,-12,4.1,7.52,16,-.25,-.15,GR); bx(OUT,4.1,16,9.92,16,-.25,-.15,GR); bx(OUT,-12,-.02,1.5,7.52,-.25,-.15,GR); bx(OUT,-12,16,-12,-.02,-.2,-.1,CO); bx(OUT,-12,-.02,-.02,1.5,-.2,-.1,CO)
bx(OUT,-6,16,11.5,11.6,-.15,1.7,FE); bx(OUT,-.4,8.6,-.6,7.8,2.72,2.8,BD); bx(OUT,3.6,8.6,7.8,10.5,2.72,2.8,BD); bx(OUT,7.86,7.89,-.3,10,-.1,2.75,BD)
bx(OUT,4.262,7.86,3.12,3.75,H-.03,H,BD); bx(OUT,4.262,7.86,5.72,6.30,H-.03,H,BD)
# light
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(.74,.85,1,1); bg.inputs[1].default_value=2.6
def sun_dir(b,e): t=r(157.35-b); e=r(e); return Vector((math.cos(t)*math.cos(e),math.sin(t)*math.cos(e),math.sin(e)))
L=bpy.data.lights.new('sun','SUN'); L.energy=26; L.angle=r(1.2); L.color=(1,.93,.82); lo=bpy.data.objects.new('sun',L); S.collection.objects.link(lo); lo.rotation_euler=sun_dir(92,34).to_track_quat('Z','Y').to_euler()
def area(x,y,z,sx,sy,e,d,col=(.95,.975,1)):
    A=bpy.data.lights.new('a','AREA'); A.shape='RECTANGLE'; A.size=sx; A.size_y=sy; A.energy=e; A.color=col; o=bpy.data.objects.new('a',A); S.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=Vector(d).to_track_quat('-Z','Z' if abs(d[2])<.5 else 'Y').to_euler(); o.visible_camera=False
warm=(1,.955,.89)
area(6.045,9.86,1.5,1.45,1.15,20,(0,-1,0)); area(4.17,8.655,1.8,1.45,.55,6,(1,0,0)); area(6.045,8.0,2.27,2.6,2.4,8,(0,0,-1),warm); area(6.045,8.0,.9,2.4,2.2,3,(0,0,1),warm)
area(6.045,.02,2.02,2.6,.42,15,(0,1,-.15)); area(6.045,1.6,2.27,2.6,2.0,15,(0,0,-1),warm); area(6.045,1.6,.9,2.4,1.9,4,(0,0,1),warm)
area(.02,3.085,1.5,1.75,1.45,26,(1,0,0)); area(.02,6.295,1.5,.55,1.45,9,(1,0,0)); area(2.355,.02,2.02,2.6,.42,15,(0,1,-.15)); area(3.66,7.48,1.6,.6,.55,6,(0,-1,0))
area(2.2,1.7,2.27,3.2,2.4,17,(0,0,-1),warm); area(2.0,4.4,2.45,3.0,1.9,15,(0,0,-1),warm); area(2.2,6.2,2.45,3.2,.8,11,(0,0,-1),warm); area(2.2,2.0,1.0,3,3,4,(0,0,1),warm); area(2.2,5.0,1.2,3,2.6,5,(0,0,1),warm)
area(5.6,4.75,2.45,2.2,1.2,13,(0,0,-1),warm); area(7.4,4.75,2.45,.6,1.4,7,(0,0,-1),warm); area(5.8,4.75,1.2,2.6,1.2,2.5,(0,0,1),warm)
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.max_bounces=8; S.cycles.diffuse_bounces=6; S.cycles.sample_clamp_indirect=4
S.view_settings.view_transform='Filmic'; S.view_settings.look='None'; S.view_settings.exposure=.3
C.view_layer.update()
for k in G: o=join(G[k],k); print(k,len(o.data.vertices),len(o.data.polygons))
join(OUT,'OUT'); bpy.ops.wm.save_as_mainfile(filepath='/home/claude/room/unit.blend')
