exec(open('/home/claude/an.py').read())
# per unit, normalised: x from living outer side towards beds
MIR={3,5,8,11,15,16}
for u in M['units']:
    n=u['n']; b=u['blk']; a,c=u['lx0'],u['lx1']; f=(lambda x:c-x) if n in MIR else (lambda x:x-a)
    # vertical wall segments near the living/bed wall: scan solid at x just inside
    polys=[[[(f(p[0]),p[1]) for p in q] for q in w] for w in I[b]['walls']+I[b]['lining']]
    def inside(x,y):
        r=False
        for w in polys:
            t=False
            for q in w:
                j=len(q)-1
                for i in range(len(q)):
                    (x1,y1),(x2,y2)=q[i],q[j]
                    if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: t=not t
                    j=i
            r=r or t
        return r
    def scan(fn,lo,hi,s=2):
        out=[];st=None;v=lo
        while v<=hi:
            k=fn(v)
            if k and st is None: st=v
            if not k and st is not None: out.append((st,v));st=None
            v+=s
        if st is not None: out.append((st,hi))
        return out
    print(n,'x@4500',scan(lambda x:inside(x+.5,4500.5),-300,8300,2)); print('  x@1000',scan(lambda x:inside(x+.5,1000.5),-300,8300,2)); print('  x@9000',scan(lambda x:inside(x+.5,9550.5),-300,8300,2))
    xw=[s for s in scan(lambda x:inside(x+.5,1000.5),3000,5000,2)][0]; xm=sum(xw)/2; print('  bedwall',xw,'gaps:',scan(lambda y:not inside(xm+.3,y+.5),200,9700,2))
    print('  y@x=1500',scan(lambda y:inside(1500.5,y+.5),0,9990,2),' y@xm+400',scan(lambda y:inside(xw[1]+400.5,y+.5),0,9990,2),'y@+2500',scan(lambda y:inside(xw[1]+2500.5,y+.5),0,9990,2))
    print('  linen walls x@3500',scan(lambda x:inside(x+.5,3500.5),3500,8300,2),'x@6000',scan(lambda x:inside(x+.5,6040.5),3500,8300,2))
    for o in M['openings']:
        if o['blk']==b and ((o['face'] in 'WE' and ((o['face']=='W')==(a==0)) and (a==0 or c==31866)) or (o['face'] not in 'WE' and a<=o['lx']<=c)):
            print('   ',o['face'],o['code'],'c',round(f(o['lx'])) if o['face'] not in 'WE' else 'end','ly',round(o['ly']),'w',o['w'],'z',o['sill'],o['sill']+o['h'])
