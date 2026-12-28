import sys
SRC=open('/home/claude/room/unit.py').read().split('\n'); LN=lambda a,b: '\n'.join(SRC[a-1:b])
LAY=[a for a in sys.argv if a.startswith('@')][-1][1:]
exec(LN(1,159))
CREAM=mat('cream','#e9e2d4',.95,.6,'#f1ebdf',130); SPLY=brick('sply','#f3f2ef','#edece8','#cbc9c4',.2,.075,.5,.002,plane='YZ')
G={k:[] for k in('B1_SHELL','B1_FURN','LK_FLOOR','LK_SHELL','LK_KIT','LK_FURN','BATH','B2_SHELL','B2_FURN')}
# ---- layouts, all in metres in the "bedroom strip" frame (bedroom wall 4.19-4.26). N: living at the rear, kitchen at the front; S: the other way round
N=dict(fam='N',x0=.09,xe=7.83,sunx=1,fd=3.684,rear=('sgd',.339,3.939),out=[],front=[],L2=False,b2=(2.158,3.03),sofa='out',b1end=None,b2end=None,bathend=None,cush='NAVY',art=True,head=2.4)
SO=dict(N,fam='S',fd=.595,rear=('door',3.228,4.098),front=[(1.71,3.51,.6,2.4)],L2=True,sofa='bed',splash=1.5)
P={'n2':N,'n3':dict(N,sunx=-1,fd=.595,L2=True,b2=(2.758,3.63),kitflip=True,cush='CORAL'),
 'n8':dict(N,x0=.243,sunx=-1,rear=('sgd',.64,3.64),out=[(5.095,6.595,.9,2.1),(2.685,4.185,.9,2.1)],art=False),
 'n4':dict(N,xe=7.676,b1end=(7.345,8.845,1.5,2.1),b2end=(.395,1.895,1.8,2.4),bathend=(3.99,5.49,1.8,2.4)),
 's10':SO,'s12':dict(SO,xe=7.676,b2end=(.845,2.345,1.8,2.4),bathend=(3.99,5.49,1.8,2.4)),
 's9':dict(SO,x0=.243,fd=None,front=[(1.005,3.705,1.8,2.25)],out=[(2.185,3.985,.75,2.25),(5.095,6.595,1.25,2.25)],splash=1.18,cush='CORAL',head=2.25),
 's13':dict(SO,x0=.243,fd=3.684,rear=('door',3.229,4.099),front=[(.769,2.569,.6,2.4)],out=[(1.645,3.445,1.8,2.4),(5.095,6.595,1.8,2.4)],sofa='out',cush='CORAL',art=False),
 's16':dict(SO,x0=.243,sunx=-1,fd=3.684,rear=('door',3.229,4.099),front=[(.769,2.569,.6,2.4)],out=[(1.795,3.295,.9,2.4),(5.095,6.595,1.2,2.4)],splash=1.13,sofa='out',cush='NAVY',art=False)}[LAY]
XH,XW,XE=4.19,4.26,P['xe']; X0=P['x0']; DX=X0-.243; FL_=P['fam']=='N' or X0<.2 or LAY!='s9'
D_B2,D_L1,D_L2,D_B1=P['b2'],(3.224,3.646),(5.834,6.256),(6.45,7.322); D_BA=(4.768,5.64) if LAY=='s9' else (3.84,4.712)
if LAY=='n3': D_L1=None
if not P['L2']: D_L2=None
def tf(objs,g,sx=1,tx=0,sy=1,ty=0):
    """join, then x->sx*x+tx, y->sy*y+ty; mirrored faces are turned back the right way round"""
    o=join(objs,'t'); me=o.data
    for v in me.vertices: v.co.x=sx*v.co.x+tx; v.co.y=sy*v.co.y+ty
    if sx*sy<0: me.flip_normals()
    me.update(); g.append(o)
def endwin(g,h):
    reveal(g,'x',XE,h,.24); archi(g,'x',XE,-1,h)
B1E=[P['b1end']] if P['b1end'] else []; B2E=[P['b2end']] if P['b2end'] else []
# ================= bedroom 1
src=LN(163,175)
if not P['L2']: src=src.replace('[(4.91,7.78,0,2.12)],1); jamb','[(4.30,XE-.05,0,2.12)],1); jamb').replace('robe(g,y0,1)','robe(g,y0,1,4.30,XE-.05)')
else: src=src.replace('[(4.91,7.78,0,2.12)],1); jamb','[(4.91,XE-.05,0,2.12)],1); jamb').replace('robe(g,y0,1)','robe(g,y0,1,4.91,XE-.05)')
src=src.replace("wall(g,'x',XE,y0,y1,[],-1)","wall(g,'x',XE,y0,y1,B1E,-1)"); assert 'B1E' in src and ',XE-.05)' in src; exec(src)
for h in B1E: endwin(G['B1_SHELL'],h)
# ================= bedroom 2
hd=P['head']; src=LN(177,187).replace('FW=(4.695,7.395,1.8,2.25)','FW=(4.695,7.395,hd-.45,hd)').replace("wall(g,'x',XE,y0,y1,[],-1)","wall(g,'x',XE,y0,y1,B2E,-1)")
if LAY=='n3':
    a=src.index("wall(g,'y',y1,XW,XE"); b=src.index("skirt(g,'x',XW,1,y0"); src=src[:a]+"""wall(g,'y',3.10,5.39,XE,[(5.46,7.78,0,2.12)],-1); robe(g,3.10,-1,5.46,7.78)
wall(g,'x',XW,3.10,3.70,[(3.10,D_B2[1],0,2.04)],1); wall(g,'y',3.70,XW,5.39,[],-1); wall(g,'x',5.39,3.10,3.70,[],-1); quad(g,(XW,3.10,0),(5.39,3.10,0),(5.39,3.70,0),(XW,3.70,0),CARPET,(4.8,3.4,1)); quad(g,(XW,3.10,H),(5.39,3.10,H),(5.39,3.70,H),(XW,3.70,H),CEIL,(4.8,3.4,1)); skirt(g,'y',3.70,-1,4.33,5.39); skirt(g,'x',5.39,-1,3.115,3.688)
"""+src[b:]
    src=src.replace("[(*D_B2,0,2.04)],1); archi","[(D_B2[0],3.2,0,2.04)],1); archi").replace("leaf(g,3.0495,-1)","leaf(g,3.6495,-1)")
    a=src.index("cornice(g,XW,XE,y0,y1)"); src=src[:a]+"[bx(g,*q,H-.055,H-.0005,CEIL,.02,3) for q in((XW,XW+.055,y0,3.7),(XE-.055,XE,y0,3.1),(XW+.055,XE-.055,y0,y0+.055),(5.39,XE-.055,3.045,3.1),(XW+.055,5.39,3.645,3.7))]"+src[a+len("cornice(g,XW,XE,y0,y1)"):]
else: src=src.replace('(4.91,7.78,0,2.12)','(4.91,XE-.05,0,2.12)').replace('robe(g,y1,-1)','robe(g,y1,-1,4.91,XE-.05)')
exec(src)
for h in B2E: endwin(G['B2_SHELL'],h)
# ================= living, meals, kitchen: shell
g=G['LK_SHELL']; x0,x1,y0,y1=X0,XH,.243,7.257
room(g,x0,x1,y0,y1,None); fl=G['LK_FLOOR']; quad(fl,(x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0),PLANK,(2,3,1))
for d in(D_B2,D_BA,D_B1): quad(fl,(XH,d[0],0),(XW,d[0],0),(XW,d[1],0),(XH,d[1],0),PLANK,(4.2,d[0],1))
KA=(P['fam']=='N') # kitchen against the front wall
def win(ax,c,h,blind=True):
    s=1 if c in(x0,y0) else -1; d=-.24*s; reveal(g,ax,c,h,d); archi(g,ax,c,s,h)
    if blind: rollx(g,ax,h[0]+.02,h[1]-.02,c-.07*s,h[3]-.03,.22,s)
def exitdoor(c,h):
    s=1 if c==y0 else -1; d=-.24*s; reveal(g,'y',c,h,d,False,TRIM); archi(g,'y',c,s,h,.05,True); quad(fl,(h[0],c,0),(h[1],c,0),(h[1],c+d,0),(h[0],c+d,0),PLANK,((h[0]+h[1])/2,c,1))
ow=list(P['out']); fh=list(P['front'])
if LAY=='s9':
    wall(g,'x',x0,y0,y1,[(y0,1.056,0,2.1),*ow],1); src=SRC[194]+'\n'+SRC[195]; assert '.176' in src; exec(src); quad(fl,(0,.18,0),(x0,.18,0),(x0,1.056,0),(0,1.056,0),PLANK,(0,.6,1)); bx(g,x0+.0005,x0+.012,1.13,1.2,1.05,1.17,TRIM,.003,2)
else: wall(g,'x',x0,y0,y1,ow,1)
for h in ow: win('x',x0,h,True)
if P['fd']: D=(P['fd']-.435,P['fd']+.435,0,2.1); wall(g,'y',y0,x0,x1,[D,*fh],1); exitdoor(y0,D)
else: D=None; wall(g,'y',y0,x0,x1,fh,1)
for h in fh: win('y',y0,h,h[3]-h[2]>1)
R=(P['rear'][1],P['rear'][2],0,2.1); wall(g,'y',y1,x0,x1,[R],-1); exitdoor(y1,R)
DR=[d for d in(D_B2,D_L1,D_BA,D_L2,D_B1) if d]
wall(g,'x',x1,y0,y1,[(*d,0,2.04) for d in DR],-1)
for d in DR[:-1]: archi(g,'x',x1,-1,(*d,0,2.04),.063,True)
bar(g,'x',x1,-1,D_B1[0]-.063,D_B1[0],0,2.04,.015); bar(g,'x',x1,-1,D_B1[0]-.063,y1,2.04,2.103,.015)
for d in(D_L1,D_L2):
    if d: bx(g,4.2,4.235,d[0]+.003,d[1]-.003,.01,2.035,DOORW,.003,2); bx(g,4.196,4.2005,d[0]+.07,d[1]-.07,.2,.92,DOORW,.003,2); bx(g,4.196,4.2005,d[0]+.07,d[1]-.07,1.06,1.86,DOORW,.003,2); bx(g,4.165,4.1955,d[1]-.06,d[1]-.045,.93,1.07,STEEL,.004,2)
def skirts(ax,c,s,a,b,gaps):
    p=a
    for q0,q1 in sorted(gaps)+[(b,b)]:
        if q0-p>.03: skirt(g,ax,c,s,p,q0)
        p=max(p,q1)
kflip=P.get('kitflip'); kr=[(1.69,2.49),(.24,.86)] if KA else [(4.86,7.26)]       # where the kitchen meets the side wall
skirts('x',x1,-1,y0,y1,[(d[0]-.065,d[1]+.065) for d in DR]+(kr if kflip else []))
skirts('x',x0,1,y0,y1,([(y0,1.121)] if LAY=='s9' else [])+([] if kflip else kr))
fr=[(D[0]-.052,D[1]+.052)] if D else []
if KA: fr+= [(XH+.243-3.09,XH)] if kflip else [(x0,3.09+DX)]
skirts('y',y0,1,x0+.013,x1-.013,fr); skirts('y',y1,-1,x0+.013,x1-.013,[(R[0]-.052,R[1]+.052)]+([] if KA else [(x0,3.09+DX)])); cornice(g,x0,x1,y0,y1)
lx=[(1.1,1.0),(3.4,1.0),(1.1,2.6),(3.4,2.6),(1.5,3.5),(1.0,5.0),(2.2,5.0),(3.6,4.4),(3.6,6.0),(1.0,6.25),(2.2,6.25)]
FY=(lambda y:7.5-y) if KA else (lambda y:y); FX=(lambda x:4.433-x) if kflip else (lambda x:x+DX*.6)
dl(g,*[(FX(a),FY(b)) for a,b in lx]); fan(g,2.2,FY(1.62))
# ================= kitchen, drawn as unit 1 (rear wall, x from .243) and then moved / mirrored
x0,y1=.243,7.257; K=[]; src=LN(209,251).replace("g=G['LK_KIT']","g=K")
if KA:
    exec(src); tf(K,G['LK_KIT'],*((-1,4.433) if kflip else (1,DX)),-1,7.5)
else:
    i=src.index("ix0,ix1,iy0"); j=src.index("ry=6.657"); exec(src[:i]); rear=src[j:].split('\n'); assert '[x0,.69]' in rear[1]; rear.pop(1)
    rear='\n'.join(rear).replace('bx(g,.69,2.09,ry+.02','bx(g,.8445,2.09,ry+.02').replace('bx(g,.69,2.09,ry+.05','bx(g,.8,2.09,ry+.05').replace('bx(g,.69,2.09,ry-.02','bx(g,.8635,2.09,ry-.02').replace('doors([.69,1.11],ry+.02,-1,.12,T0)','doors([.866,1.11],ry+.02,-1,.12,T0)').replace('quad(g,(.69,y1-.004,T1)','quad(g,(x0,y1-.004,T1)').replace('(.69,y1-.004,1.5),SPL','(x0,y1-.004,1.5),SPL').replace('for a,b in((.69,1.11),(1.71,2.09))','for a,b in((x0,.69),(.69,1.11),(1.71,2.09))')
    exec(rear)
    def topq(ix0,ix1,iy0,iy1,sx0,sx1,sy0,sy1):
        global gx,gy,v,f,vi
        a=src.index("gx,gy="); b=src.index("cyl(g,sc[0],sc[1]"); ns=dict(globals()); ns.update(locals()); exec(src[a:b],ns)
    S_=(.36,.73,5.53,6.05); topq(x0,.863,4.87,y1-.002,*S_); cyl(g,.545,5.79,.7005,.703,.04,STEEL)
    def doorsx(ys,x,z0,z1):
        for a,b in zip(ys[:-1],ys[1:]): bx(g,x,x+.018,a+.0015,b-.0015,z0+.0015,z1-.0015,CAB,.002,2); bx(g,x+.0185,x+.036,(a+b)/2-.08,(a+b)/2+.08,z1-.05,z1-.04,DARK,.003,2)
    bx(g,x0,.843,4.89,5.4899,.12,T0-.0005,CAB); bx(g,x0,.843,5.49,6.0899,.12,.69,CAB); bx(g,.823,.843,5.49,6.0899,.6901,T0-.0005,CAB); bx(g,x0,.27,5.49,6.0899,.6901,T0-.0005,CAB); bx(g,x0,.843,6.09,y1-.002,.12,T0-.0005,CAB); bx(g,x0,.79,4.9,y1-.002,0,.12,DARK); bx(g,x0,.845,4.872,4.8899,0,T0-.0005,CAB,.002,2)
    bx(g,.8435,.862,4.8915,5.4885,.12,T0-.002,INOX,.003,2); bx(g,.8625,.882,4.95,5.43,.8,.812,STEEL,.004,2); doorsx([5.49,5.79,6.09,6.63],.843,.12,T0)
    tx,ty=.30,5.79; cyl(g,tx,ty,T1,T1+.02,.026,STEEL); cyl(g,tx,ty,T1+.02,T1+.27,.012,STEEL)
    for i in range(9):
        p=lambda t:Vector((tx+.08-.08*math.cos(t),ty,T1+.27+.08*math.sin(t))); A_,B_=p(math.pi*i/9),p(math.pi*(i+1)/9); o=cyl(g,0,0,0,(B_-A_).length+.003,.012,STEEL,None,16); o.matrix_world=Matrix.Translation(A_)@(B_-A_).to_track_quat('Z','Y').to_matrix().to_4x4()
    cyl(g,tx+.16,ty,T1+.21,T1+.27,.012,STEEL); bx(g,tx-.006,tx+.006,ty+.012,ty+.075,T1+.05,T1+.062,STEEL,.004,2)
    quad(g,(x0+.004,4.87,T1),(x0+.004,y1,T1),(x0+.004,y1,P['splash']),(x0+.004,4.87,P['splash']),SPLY,(2,6,1.2))
    # island
    ia,ib,ja,jb=1.70,3.10,4.95,5.67; bx(g,ia,ib,ja,jb,T0,T1,STONE,.003,2); bx(g,ia+.02,ib-.02,5.2,jb-.02,.12,T0-.0005,CAB); bx(g,ia+.02,ib-.02,5.22,jb-.07,0,.12,DARK); doors([ia+.02,2.173,2.627,ib-.02],jb-.02,1,.12,T0)
    for a in(ia,ib-.02): bx(g,a,a+.0199,ja+.01,jb-.01,0,T0-.0005,CAB,.002,2)
    bx(g,1.95,2.33,5.2,5.47,T1+.0005,T1+.02,OAKX,.006,3)
    for a,b,m in((2.07,5.33,ORANGE),(2.16,5.37,CORAL),(2.14,5.29,ORANGE)): lathe(g,a,b,[(.001+.036*math.sin(math.pi*k/10),T1+.056-.036*math.cos(math.pi*k/10)) for k in range(11)],m,20)
    plant(g,2.82,5.42,T1+.0005,.17,.2,120,seed=9,lw=1.2); tf(K,G['LK_KIT'],1,DX)
# ================= living furniture, drawn as unit 1 and then moved / mirrored
src=LN(253,294).replace('r(-64),r(-12),CORAL,37',"r(-64),r(-12),"+P['cush']+",37"); mk=['# sofa against','# coffee table','# TV unit','# big plant','# dining','for cx in(1.583,2.27):','o=[bx(g,-.4,.4']
cut=[0]+[src.index(m) for m in mk]+[len(src)]; blk=[src[a:b] for a,b in zip(cut[:-1],cut[1:])]; F=G['LK_FURN']
def piece(i,*t): 
    global g; g=[]; exec(blk[i],globals()); tf(g,F,*t)
mx=X0+XH                                        # mirror across the living room
if KA:
    for i in(0,1,2): piece(i,-1,mx,-1,6.99)
    k=.80 if LAY=='n3' else 1.0; yc=5.27 if LAY=='n3' else 5.555; piece(3,-1,4.433,k,yc-1.76*k)
    piece(4,1,DX,1,1.72); piece(5,1,.45 if kflip else 0,-1,7.353); piece(6,*((-1,4.433) if kflip else (1,-.06)),-1,7.5)
    if P['art']: piece(7,-1,mx,-1,6.99)
else:
    s13=P['sofa']=='out'
    for i in(0,1,2): piece(i,*((-1,mx) if s13 else (1,0)))
    piece(3,*((-1,4.433,.9,1.5-1.76*.9) if s13 else (1,DX)))
    piece(4,1,DX,1,.05 if not s13 else .1); piece(5,1,DX*.6); piece(6,1,.50+DX,1,-.06)
    if P['art']: piece(7)
# ================= bathroom (drawn as unit 1, turned over front to back where the CAD has the door at the front)
sh=XE-7.83; D0=D_BA; D_BA=(4.768,5.64); BE=[P['bathend']] if P['bathend'] else []
src=LN(296,320).replace("g=G['BATH']; y0,y1=3.77,5.71; SX=6.93","g=[]; y0,y1=3.77,5.71; SX=6.93+sh").replace('(7.38,4.74)','(7.38+sh,4.74)').replace('(7.38','(7.38+sh').replace('+sh+sh','+sh')
src=src.replace("wall(g,'x',XE,y0,y1,[],-1,WTY,0,2.1); wall(g,'x',XE,y0,y1,[],-1,None,2.1,H)","wall(g,'x',XE,y0,y1,BE,-1,WTY,0,2.1); wall(g,'x',XE,y0,y1,BE,-1,None,2.1,H)"); assert 'BE' in src; exec(src)
for h in BE: reveal(g,'x',XE,h,.24)
flipb=LAY!='s9'; tf(g,G['BATH'],1,0,*((-1,9.48) if flipb else (1,0))); D_BA=D0
# ================= outside, blockers, light
OUT=[]; GR=mat('gr','#6f8f45',1); FE=mat('fe','#8a6a4c',1); BD=mat('bd','#c9cdd0',.9); CO=mat('co','#b4b2ac',.9)
bx(OUT,-12,4.1,7.52,16,-.25,-.15,GR); bx(OUT,4.1,16,9.92,16,-.25,-.15,GR); bx(OUT,-12,16,-12,-.02,-.2,-.1,CO); bx(OUT,-6,16,11.5,11.6,-.15,1.7,FE)
bx(OUT,-.2,8.6,-1.2,8.1,2.72,2.8,BD); bx(OUT,3.6,8.6,8.1,10.5,2.72,2.8,BD)
ends=B1E+B2E+BE; bx(OUT,XE+(.35 if ends else .03),XE+.4,-.3,10,-.1,2.75,BD)
if X0<.2: bx(OUT,-.1,.05,-1.2,7.5,-.1,2.75,BD)
else: bx(OUT,-12,-.02,-.02,7.52,-.25,-.15,GR)
bx(OUT,4.262,XE,3.12 if LAY!='n3' else 3.71,3.75,H-.03,H,BD); bx(OUT,4.262,XE,5.72,6.30,H-.03,H,BD)
src=LN(327,331); exec(src); d=sun_dir(92,34); d=Vector((d.x*P['sunx'],d.y*(1 if KA else -1),d.z)); lo.rotation_euler=d.to_track_quat('Z','Y').to_euler(); exec(LN(332,332))
warm=(1,.955,.89); 
def wl(ax,c,h,dr,k=11.5):
    w,q=h[1]-h[0]-.05,h[3]-h[2]-.05; e=k*w*q*(1.35 if q<.5 else 1); m,z=(h[0]+h[1])/2,(h[2]+h[3])/2
    if ax=='x': area(c,m,z,w,q,e,(dr,0,0))
    else: area(m,c,z,w,q,e,(0,dr,-.15 if q<.5 else 0))
exec(SRC[333].split('area(6.045,8.0,2.27')[0]) if False else None
wl('y',9.86,(5.295,6.795,.9,2.1),-1); wl('x',4.17,(7.9,9.41,1.5,2.1),1,7.5); area(6.045,8.0,2.27,2.6,2.4,8,(0,0,-1),warm); area(6.045,8.0,.9,2.4,2.2,3,(0,0,1),warm)
wl('y',.02,(4.695,7.395,hd-.45,hd),1); area(6.045,1.6,2.27,2.6,2.0,15,(0,0,-1),warm); area(6.045,1.6,.9,2.4,1.9,4,(0,0,1),warm)
for h in ends: wl('x',XE+.22,h,-1,8)
for h in P['out']: wl('x',X0-.223,h,1)
for h in P['front']: wl('y',.02,h,1,10)
if P['rear'][0]=='sgd': wl('y',7.48,(R[0],R[1],.05,2.05),-1,7)
else: area((R[0]+R[1])/2,7.48,1.6,.6,.55,6,(0,-1,0))
if LAY=='s9': pass
for x,y,z,a,b,e,dr in((2.2,1.7,2.27,3.2,2.4,17,-1),(2.0,4.4,2.45,3.0,1.9,15,-1),(2.2,6.2,2.45,3.2,.8,11,-1),(2.2,2.0,1.0,3,3,4,1),(2.2,5.0,1.2,3,2.6,5,1)): area(x,FY(y),z,a,b,e,(0,0,dr),warm)
exec(LN(337,338))
exec(LN(339,342).split('for k in G')[0])
if any(a=='nojoin' for a in sys.argv): pass
for k in G: o=join(G[k],k); print(k,len(o.data.vertices),len(o.data.polygons))
join(OUT,'OUT'); bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/room/{LAY}.blend')
