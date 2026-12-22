import http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8796),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2); pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8796/index.html#/home'); pg.wait_for_timeout(1500)
    a=pg.evaluate("getComputedStyle(document.getElementById('tape-track')).animationName")
    x1=pg.evaluate("document.querySelector('.tape-set a').getBoundingClientRect().left"); pg.wait_for_timeout(1500); x2=pg.evaluate("document.querySelector('.tape-set a').getBoundingClientRect().left")
    print('phone animation',a,'moved',round(x2-x1,1),'dup hidden',pg.evaluate("getComputedStyle(document.querySelectorAll('.tape-set')[1]).display"),'scrollable',pg.evaluate("(w=>w.scrollWidth>w.clientWidth)(document.querySelector('.tape-win'))"))
    # header height stable across ticks
    hs=set()
    for k in range(4): hs.add(pg.evaluate("Math.round(document.querySelector('header.top').getBoundingClientRect().height)")); pg.wait_for_timeout(1000)
    print('header heights over 4s',hs,'page width',pg.evaluate('document.documentElement.scrollWidth'))
    pg.screenshot(path='/tmp/ph-tape.png')
    d=b.new_context(viewport={'width':1440,'height':900}).new_page(); d.on('pageerror',lambda e: errs.append(str(e)))
    d.goto('http://127.0.0.1:8796/index.html#/home'); d.wait_for_timeout(1500)
    y1=d.evaluate("document.querySelector('.tape-set a').getBoundingClientRect().left"); d.wait_for_timeout(1000); y2=d.evaluate("document.querySelector('.tape-set a').getBoundingClientRect().left")
    print('desktop still scrolls',round(y2-y1,1))
    print('errors',errs); b.close()
srv.shutdown()
