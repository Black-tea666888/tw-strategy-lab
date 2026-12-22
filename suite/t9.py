import http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8770),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); ctx=b.new_context(viewport={'width':390,'height':760},is_mobile=True,has_touch=True); pg=ctx.new_page()
    pg.on('pageerror',lambda e: errs.append(str(e)))
    for hh in ['markets','strategy','paper','check']:
        pg.goto('http://127.0.0.1:8770/index.html#/'+hh); pg.wait_for_timeout(1000)
        pg.evaluate('window.scrollTo(0,900)'); pg.wait_for_timeout(100)
        pg.set_viewport_size({'width':390,'height':844}); pg.wait_for_timeout(400)
        y1=pg.evaluate('scrollY')
        pg.set_viewport_size({'width':390,'height':760}); pg.wait_for_timeout(400)
        print(hh,'scrollY after address-bar resize',y1,pg.evaluate('scrollY'))
    pg.goto('http://127.0.0.1:8770/index.html#/markets'); pg.wait_for_timeout(800); pg.evaluate('window.scrollTo(0,900)')
    pg.evaluate("location.hash='#/signals'"); pg.wait_for_timeout(400); print('new page scrollY',pg.evaluate('scrollY'))
    print('errors',errs); b.close()
srv.shutdown()
