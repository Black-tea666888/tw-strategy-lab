import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8769),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1440,'height':1000})
    pg.on('pageerror',lambda e: errs.append(str(e)))
    base='http://127.0.0.1:8769/index.html'
    pg.goto(base+'#/paper'); pg.wait_for_timeout(1200)
    print('sym',pg.input_value('#pt-symbol'))
    pg.fill('#pt-qty','1000'); pg.click('#pt-submit'); pg.wait_for_timeout(200); print('confirm',pg.inner_text('#pt-confirm .cf'))
    pg.click('#pt-ok'); pg.wait_for_timeout(300)
    print('pos rows',pg.locator('#pt-pos tbody tr').count(),'|',pg.inner_text('#pt-cards'))
    # limit order far below -> stays open
    pg.select_option('#pt-type','lmt'); pg.fill('#pt-lmt','100'); pg.fill('#pt-qty','1000'); pg.click('#pt-submit'); pg.click('#pt-ok'); pg.wait_for_timeout(300)
    print('open rows',pg.locator('#pt-open tbody tr').count(), pg.inner_text('#pt-open tbody'))
    # oversell
    pg.select_option('#pt-type','mkt'); pg.click('#pt-side button[data-v=sell]'); pg.fill('#pt-qty','5000'); pg.click('#pt-submit'); pg.click('#pt-ok'); pg.wait_for_timeout(200); print('msg',pg.inner_text('#pt-msg'))
    # close position
    pg.locator('#pt-pos button[data-close]').first.click(); pg.wait_for_timeout(200); pg.click('#pt-ok'); pg.wait_for_timeout(300)
    print('after close pos',pg.locator('#pt-pos tbody tr').first.inner_text(),'| fills',pg.locator('#pt-fills tbody tr').count())
    pg.reload(); pg.wait_for_timeout(1200); print('persist fills',pg.locator('#pt-fills tbody tr').count())
    pg.screenshot(path='/tmp/paper.png')
    pg.goto(base+'#/signals'); pg.wait_for_timeout(800); print('signals rows',pg.locator('#sg-table tbody tr').count(),pg.inner_text('#sg-cards'))
    pg.check('#sg-changed'); pg.wait_for_timeout(200); print('changed rows',pg.locator('#sg-table tbody tr').count())
    pg.screenshot(path='/tmp/signals.png')
    pg.goto(base+'#/sizer'); pg.wait_for_timeout(500); print('sizer',pg.inner_text('#sz-cards'))
    for hh in ['home','markets','paper','signals','sizer','check','strategy','portfolio','optimize','compare','robust','methods']:
        pg.goto(base+'#/'+hh); pg.wait_for_timeout(500); print(hh,len(re.findall(r'[㐀-鿿]',pg.inner_text('main'))),end='; ')
    print(); print('errors',errs); b.close()
srv.shutdown()
