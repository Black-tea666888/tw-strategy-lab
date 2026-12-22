import http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8792),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
MOCK=open('/tmp/t12.py').read().split('MOCK_APP="""')[1].split('"""')[0]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for signed in [False, True]:
        ctx=b.new_context(viewport={'width':390,'height':760},is_mobile=True,has_touch=True)
        ctx.route('https://www.gstatic.com/**', lambda r: r.fulfill(body=MOCK if 'app-compat' in r.request.url else '/* */', content_type='application/javascript'))
        pg=ctx.new_page()
        loads=[0]; pg.on('load',lambda: loads.__setitem__(0,loads[0]+1))
        pg.goto('http://127.0.0.1:8792/index.html#/home'); pg.wait_for_timeout(500)
        if signed: pg.evaluate("localStorage.setItem('__signed','1')"); pg.reload(); pg.wait_for_timeout(4000)
        for hh in ['home','markets','learn','analyze','paper']:
            pg.goto('http://127.0.0.1:8792/index.html#/'+hh); pg.wait_for_timeout(1500)
            pg.evaluate('window.scrollTo(0,600)'); ys=[]
            for k in range(12):
                pg.wait_for_timeout(500); ys.append(pg.evaluate('Math.round(scrollY)'))
            # layout shift measurement
            print('signed' if signed else 'anon', hh, 'scrollY samples', sorted(set(ys)), 'docH', pg.evaluate('document.body.scrollHeight'))
        print('loads',loads[0]); ctx.close()
    b.close()
srv.shutdown()
