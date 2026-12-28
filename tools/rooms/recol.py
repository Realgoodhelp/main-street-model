# colour variants of the bed linen: same UVs and light, new base colour. recol.py BLEND NPZ OUTPREFIX PART
import bpy,sys,numpy as np,math,time
blend,npz,out,which=sys.argv[-4:]
src=open('/home/claude/room/bakeL.py').read(); a=src.index("o=bpy.data.objects[which]"); b=src.index("A=bake(img('alb'")
LR=AR=2048; bpy.ops.wm.open_mainfile(filepath=blend); S=bpy.context.scene; exec(src[a:b])
_l=open('/home/claude/room/lib.py').read(); exec(_l[_l.index('def srgb'):_l.index('def mat(')])
def setc(m,c1,c2):
    for n in m.node_tree.nodes:
        if n.type=='VALTORGB': n.color_ramp.elements[0].color=srgb(c1); n.color_ramp.elements[1].color=srgb(c2)
C={'navy':(('#2d3b50','#3a4a62'),('#333f54','#3e4c63')),'sage':(('#8d9c86','#9dab96'),('#96a48f','#a3b09c')),'coral':(('#c8765a','#d4876c'),('#bf7058','#cc8168')),'cream':(('#ddd3c0','#e8dfcf'),('#cfc4b0','#dbd1bf'))}
base='navy' if which=='B1_FURN' else 'sage'; M=[bpy.data.materials[n] for n in (('navy','navyh') if base=='navy' else ('sage','sageh'))]
A0=np.load(npz)['A']; T=bake(img('t',AR),'DIFFUSE',{'COLOR'},6,0); d=np.abs(T-A0).max(2); print('same layout: differing texels',float((d>.03).mean()))
for c in C:
    if c==base: continue
    for m,q in zip(M,C[c]): setc(m,*q)
    A=bake(img('a'+c,AR),'DIFFUSE',{'COLOR'},6,0); np.savez('/home/claude/room/A_'+out+'_'+c+'.npz',A=A)
