import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8776),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1440,'height':1000}); pg.on('pageerror',lambda e: errs.append(str(e)))
    base='http://127.0.0.1:8776/index.html'
    pg.goto(base+'#/challenge'); pg.wait_for_timeout(1500)
    print(pg.inner_text('#ch-rules').replace('\n',' | ')[:300])
    pg.select_option('#ch-size','1M'); pg.click('#ch-start'); pg.wait_for_timeout(500)
    print(pg.inner_text('#ch-day'),'|',pg.inner_text('#ch-date'))
    print(pg.inner_text('#ch-spec'))
    pg.select_option('#ch-sym','TX'); pg.fill('#ch-qty','6'); pg.click('#ch-buy'); pg.wait_for_timeout(200); print('limit msg',pg.inner_text('#ch-msg'))
    pg.select_option('#ch-sym','TMF'); pg.fill('#ch-qty','2'); pg.click('#ch-buy'); pg.wait_for_timeout(200); print('pos',pg.inner_text('#ch-pos tbody'))
    pg.click('#ch-next5'); pg.wait_for_timeout(300); print('after 5',pg.inner_text('#ch-cards').replace('\n',' | ')[:250]); print('log rows',pg.locator('#ch-log tbody tr').count(),pg.inner_text('#ch-status'))
    pg.select_option('#ch-sym','MTX'); pg.fill('#ch-qty','10'); pg.click('#ch-sell'); pg.wait_for_timeout(200); print('pos2',pg.inner_text('#ch-pos tbody').replace('\n',' '))
    for k in range(40):
        if pg.is_disabled('#ch-next'): break
        pg.click('#ch-next'); pg.wait_for_timeout(40)
    print('status',pg.inner_text('#ch-status').replace('\n',' | ')); print(pg.inner_text('#ch-msg'))
    pg.screenshot(path='/tmp/ch.png')
    pg.reload(); pg.wait_for_timeout(1500); print('persist',pg.inner_text('#ch-day'))
    pg.click('#ch-quit'); pg.wait_for_timeout(200); print('setup visible',pg.is_visible('#ch-setup'))
    pg.goto(base+'#/markets'); pg.wait_for_timeout(800); print('seg',pg.inner_text('#m-seg'))
    pg.goto(base+'#/paper'); pg.wait_for_timeout(800); print('paper has ES',any('SIMIDX' in o for o in pg.eval_on_selector_all('#pt-symbol option','e=>e.map(x=>x.value)')))
    print('cjk',len(re.findall(r'[㐀-鿿]',pg.inner_text('main'))))
    print('errors',errs); b.close()
srv.shutdown()
