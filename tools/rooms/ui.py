import sys,cv2,numpy as np
exec(open('/home/claude/shot2.py').read().split('with sync_playwright')[0].replace('V=sys.argv[1]',''))
units=sys.argv[1].split(','); ims=[]
import shutil; shutil.copy('main-street-model/index.html','t/live.html')
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
    for mob in(False,True):
        c=b.new_context(viewport={'width':390,'height':300} if mob else {'width':524,'height':393},has_touch=mob,is_mobile=mob); pg=c.new_page(); pg.set_default_timeout(250000); pg.on('pageerror',lambda e:print('ERR',str(e)[:300])); pg.on('console',lambda m:print(m.type,m.text[:200]) if m.type in('warning','error') and 'GPU stall' not in m.text else None)
        reqs=[]; pg.on('request',lambda q:reqs.append(q.url) if '/rooms/' in q.url else None)
        pg.route(lambda u:'127.0.0.1' not in u,route); pg.goto('http://127.0.0.1:8123/f_live.html',wait_until='commit'); pg.wait_for_timeout(15000)
        f=[x for x in pg.frames if x.url.endswith('/live.html')][0]; pg.screenshot(path='/tmp/s.png'); ims.append(cv2.imread('/tmp/s.png')); print('files at start',len(reqs))
        for n in units:
            f.evaluate(f"(()=>{{const s=document.getElementById('insideSel'); s.value='{n}'; s.dispatchEvent(new Event('change'));}})()")
            for _ in range(80):
                pg.wait_for_timeout(1000)
                if f.evaluate("document.getElementById('insideBtn').textContent")=='Back outside': break
            pg.wait_for_timeout(5000); print('phone' if mob else 'desk',n,f.evaluate("document.getElementById('insideBtn').textContent+' '+document.getElementById('insideSel').value"),'files',len(reqs)); pg.screenshot(path='/tmp/s.png'); ims.append(cv2.imread('/tmp/s.png'))
        f.evaluate("document.getElementById('insideBtn').click()"); pg.wait_for_timeout(9000); print(f.evaluate("document.getElementById('insideBtn').textContent")); pg.screenshot(path='/tmp/s.png'); ims.append(cv2.imread('/tmp/s.png')); c.close()
    b.close()
k=len(ims)//2; R=[np.hstack(ims[:k]),np.hstack(ims[k:])]; w=max(x.shape[1] for x in R); cv2.imwrite('t/ui.jpg',np.vstack([np.pad(x,((0,0),(0,w-x.shape[1]),(0,0))) for x in R]))
