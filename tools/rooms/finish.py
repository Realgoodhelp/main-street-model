import numpy as np,sys,bpy,os,ctypes,cv2
S=bpy.context.scene; S.view_settings.view_transform='Filmic'; S.view_settings.look='None'; S.view_settings.exposure=float(sys.argv[-1])
S.render.image_settings.file_format='PNG'
lib=ctypes.CDLL('/home/claude/room/fil.so'); fp=lambda a:a.ctypes.data_as(ctypes.c_void_p); cf=ctypes.c_float
NAMES=['B1_SHELL','B1_FURN','LK_FLOOR','LK_SHELL','LK_KIT','LK_FURN','BATH','B2_SHELL','B2_FURN']
import gzip; from PIL import Image; OUT='/home/claude/rooms1/'; os.makedirs(OUT,exist_ok=True)
if len(sys.argv)>2: NAMES=sys.argv[1].split(',')
for w in NAMES:
    if not os.path.exists(f'/home/claude/room/{w}.npz'): continue
    z=np.load(f'/home/claude/room/{w}.npz'); A,E,L,N,Q=[np.ascontiguousarray(z[k],np.float32) for k in 'AELNQ']; r=L.shape[0]
    M=((A.sum(2)>.001)&(L.sum(2)>.006)).astype(np.uint8); g=np.log2(L+.02).astype(np.float32); O=np.empty_like(g)
    for sl in(1.2,.5,.3): lib.filt(fp(g),fp(N),fp(Q),fp(M),fp(O),r,4,cf(.025),cf(.25),cf(sl)); g=O.copy()
    F=A*np.maximum(2**g-.02,0)+E; F[M==0]=0; m=M.copy(); k=np.ones((3,3),np.float32)
    for _ in range(16):   # bleed colour out past the island edges
        c=cv2.filter2D(m.astype(np.float32),-1,k,borderType=cv2.BORDER_CONSTANT); b=cv2.filter2D(F*m[...,None],-1,k,borderType=cv2.BORDER_CONSTANT); e=(m==0)&(c>0); F[e]=b[e]/c[e][:,None]; m[e]=1
    print(w,'cover',round(M.mean(),2),'light',np.percentile((2**g-.02)[M>0],[5,50,95,99]).round(2))
    im=bpy.data.images.new(w,r,r,float_buffer=True,alpha=False); o=np.ones((r,r,4),np.float32); o[:,:,:3]=F; im.pixels.foreach_set(o.ravel()); im.update()
    im.save_render('/tmp/x.png',scene=S); n='unit1_'+w.lower()
    Image.open('/tmp/x.png').convert('RGB').save(OUT+n+'.webp',quality=82,method=5)
    open(OUT+n+'.bin.gz','wb').write(gzip.compress(open(f'/home/claude/room/{w.lower()}.bin','rb').read(),9))
