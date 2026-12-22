import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8774),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); ctx=b.new_context(viewport={'width':1440,'height':1000},permissions=['clipboard-read','clipboard-write']); pg=ctx.new_page()
    pg.on('pageerror',lambda e: errs.append(str(e)))
    base='http://127.0.0.1:8774/index.html'
    pg.goto(base+'#/builder'); pg.wait_for_timeout(1500)
    print('symbol',pg.input_value('#bd-symbol')); print(pg.inner_text('#bd-plain'))
    print(pg.inner_text('#bd-cards').replace('\n',' | '))
    for i in range(5):
        pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.select_option('#bd-preset',str(i)); pg.wait_for_timeout(300)
        print(i,pg.inner_text('#bd-plain')[:110],'||',pg.locator('#bd-cards .v').first.inner_text(),pg.locator('#bd-cards .v').nth(4).inner_text())
    pg.click('#bd-add-e'); pg.wait_for_timeout(100)
    rows=pg.locator('#bd-entry .cond'); print('entry rows',rows.count())
    last=rows.nth(rows.count()-1); last.locator('.bd-ind[data-side=r]').select_option('value'); last.locator('.bd-n[data-side=r]').fill('100'); last.locator('.bd-n[data-side=r]').dispatch_event('change')
    print(pg.inner_text('#bd-plain')[:200]); pg.click('#bd-run'); pg.wait_for_timeout(300)
    pg.click('#bd-save'); print(pg.inner_text('#bd-msg')); print('saved opts',pg.locator('#bd-saved option').count())
    pg.click('#bd-share'); pg.wait_for_timeout(300); url=pg.evaluate('navigator.clipboard.readText()'); print('share',url[:80])
    pg2=ctx.new_page(); pg2.on('pageerror',lambda e: errs.append(str(e))); pg2.goto(url); pg2.wait_for_timeout(1500); print('loaded share',pg2.inner_text('#bd-plain')[:200])
    pg.locator('#bd-entry button.rm').first.click(); pg.wait_for_timeout(100); print('after remove',pg.locator('#bd-entry .cond').count())
    pg.click('#bd-run'); pg.wait_for_timeout(300)
    box=pg.locator('#bd-chart').bounding_box(); pg.mouse.move(box['x']+500,box['y']+100); pg.wait_for_timeout(100)
    pg.screenshot(path='/tmp/builder.png',full_page=False)
    print('cjk',len(re.findall(r'[㐀-鿿]',pg.inner_text('main'))))
    pg.select_option('#lang-select','zh-TW'); pg.wait_for_timeout(500); pg.goto(base+'#/builder'); pg.wait_for_timeout(600); print('zh',pg.inner_text('#bd-plain')[:120]); pg.select_option('#lang-select','en')
    m=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page(); m.on('pageerror',lambda e: errs.append(str(e)))
    m.goto(base+'#/builder'); m.wait_for_timeout(1500); print('phone sw',m.evaluate('document.documentElement.scrollWidth')); m.screenshot(path='/tmp/ph-builder.png')
    print('errors',errs); b.close()
srv.shutdown()
