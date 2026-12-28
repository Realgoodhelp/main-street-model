import sys,json
exec(open('/home/claude/shot2.py').read().split('with sync_playwright')[0].replace('V=sys.argv[1]',''))
import cv2,numpy as np
# usage: tt.py out.jpg W H cols < json list of [js, shoot?]
out,W,H,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); jobs=json.load(sys.stdin); ims=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    pg=b.new_context(viewport={'width':W,'height':H}).new_page(); pg.set_default_timeout(280000)
    pg.on('console',lambda m:print(m.type,m.text[:300]) if m.type!='log' and 'GPU stall' not in m.text else None); pg.on('pageerror',lambda e:print('ERR',str(e)[:400])); pg.route(lambda u:'127.0.0.1' not in u,route)
    pg.on("requestfailed",lambda q:print("missing",q.url[-50:]) if "rooms" in q.url else None); pg.on("response",lambda q:print("404",q.url[-50:]) if q.status==404 else None)
    pg.goto('http://127.0.0.1:8123/tt.html',wait_until='commit'); pg.wait_for_function('window.__ready')
    pg.add_style_tag(content='.card,#hint,#north,#restore,#inside{display:none!important}')
    for js,sh in jobs:
        r=pg.evaluate(js); 
        if r is not None: print(r)
        if sh: pg.screenshot(path='/tmp/s.png'); ims.append(cv2.imread('/tmp/s.png'))
    b.close()
if ims:
    while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)]),[1,88])
