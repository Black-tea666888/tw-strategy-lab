import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8768),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    for name,vp,mob in [('desk',{'width':1440,'height':900},False),('phone',{'width':390,'height':844},True)]:
        ctx=b.new_context(viewport=vp,is_mobile=mob,has_touch=mob); pg=ctx.new_page()
        pg.on('pageerror',lambda e: errs.append(str(e)))
        base='http://127.0.0.1:8768/index.html'
        for hh in ['home','markets','check','strategy','portfolio','optimize','compare','robust','methods']:
            pg.goto(base+'#/'+hh); pg.wait_for_timeout(900)
            txt=pg.inner_text('body'); sw=pg.evaluate('document.documentElement.scrollWidth')
            print(name,hh,'sw',sw,'cjk',len(re.findall(r'[㐀-鿿]',txt)))
            if hh in('home','markets','check'): pg.screenshot(path=f'/tmp/{name}-{hh}.png')
        if name=='desk':
            pg.goto(base+'#/markets'); pg.wait_for_timeout(800)
            print('rows',pg.locator('#m-table tbody tr').count())
            pg.click('#m-seg button[data-m=SIM]'); pg.wait_for_timeout(300); print('TW rows',pg.locator('#m-table tbody tr').count())
            pg.locator('#m-table th.sortable').nth(5).click(); pg.wait_for_timeout(200)
            pg.locator('button.mini[data-go=check]').first.click(); pg.wait_for_timeout(1200)
            print('after check click',pg.evaluate('location.hash'),pg.inner_text('#k-meta'))
        ctx.close()
    print('errors',errs); b.close()
srv.shutdown()
