import http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8795),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for theme in ['light','dark']:
        ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2,color_scheme=theme)
        pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
        pg.goto('http://127.0.0.1:8795/index.html#/home'); pg.wait_for_timeout(2000)
        pg.screenshot(path=f'/tmp/ph-top-{theme}.png')
        pg.evaluate('window.scrollTo(0,500)'); pg.wait_for_timeout(500); pg.screenshot(path=f'/tmp/ph-scroll-{theme}.png')
        # find overlapping elements around the tape
        r=pg.evaluate("""()=>{const t=document.getElementById('tape').getBoundingClientRect();const h=document.querySelector('header.top').getBoundingClientRect();const s=document.querySelector('aside.side').getBoundingClientRect();return {tape:[t.top,t.bottom,t.width],header:[h.top,h.bottom],side:[s.top,s.bottom], sw:document.documentElement.scrollWidth, pos:getComputedStyle(document.querySelector('header.top')).position}}""")
        print(theme,r)
        ctx.close()
    print('errors',errs); b.close()
srv.shutdown()
