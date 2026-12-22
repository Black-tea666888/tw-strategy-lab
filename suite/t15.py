import http.server,threading,functools,json
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8791),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
MOCK=open('/tmp/t12.py').read().split('MOCK_APP="""')[1].split('"""')[0]
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True)
    ctx.route('https://www.gstatic.com/**', lambda r: r.fulfill(body=MOCK if 'app-compat' in r.request.url else '/* */', content_type='application/javascript'))
    pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
    loads=[0]; pg.on('load',lambda: loads.__setitem__(0,loads[0]+1))
    pg.goto('http://127.0.0.1:8791/index.html#/markets'); pg.wait_for_timeout(800)
    remote={'u1':{'data':{k:None for k in ['twlab-challenge-v2','twlab-watch','twlab-paper-v2','twlab-builder','twlab-learn','twlab-alerts']},'updated':1}}
    pg.evaluate("r=>{localStorage.setItem('__remote',JSON.stringify(r));localStorage.setItem('__signed','1')}", remote)
    loads[0]=0; pg.reload(); pg.wait_for_timeout(9000)
    print('page loads in 9s after sign-in:',loads[0])
    print('errors',errs); b.close()
srv.shutdown()
