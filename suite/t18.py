import math,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8794),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
def circle(pg,cx,cy,rx,ry):
    pg.mouse.move(cx+rx,cy); pg.mouse.down()
    for k in range(1,41):
        a=2*math.pi*k/40; pg.mouse.move(cx+rx*math.cos(a), cy+ry*math.sin(a))
    pg.mouse.up()
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for name,vp in [('desk',{'width':1440,'height':1000}),('phone',{'width':390,'height':844})]:
        pg=b.new_context(viewport=vp,is_mobile=(name=='phone'),has_touch=(name=='phone')).new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:8794/index.html#/analyze'); pg.wait_for_timeout(1500)
        box=pg.locator('#an-chart').bounding_box()
        if name=='phone': pg.evaluate('window.scrollTo(0, %d)' % int(box['y']-40)); pg.wait_for_timeout(300); box=pg.locator('#an-chart').bounding_box()
        y0=pg.evaluate('scrollY')
        circle(pg, box['x']+box['width']*0.7, box['y']+box['height']*0.4, box['width']*0.12, box['height']*0.2)
        pg.wait_for_timeout(600)
        print(name,'title:',pg.inner_text('#an-title'),'| scroll moved',pg.evaluate('scrollY')-y0,'| circle saved',pg.evaluate('!!(window.AN||{})'))
        print(name,'hint:',pg.inner_text('#an-hint'))
        pg.screenshot(path=f'/tmp/circle-{name}.png')
    print('errors',errs); b.close()
srv.shutdown()
