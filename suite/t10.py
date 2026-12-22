import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8773),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':1440,'height':1000}); pg.on('pageerror',lambda e: errs.append(str(e)))
    base='http://127.0.0.1:8773/index.html'
    pg.goto(base+'#/markets'); pg.wait_for_timeout(1200)
    pg.locator('button.star').first.click(); pg.wait_for_timeout(200)
    pg.click('#m-seg button[data-m=WATCH]'); pg.wait_for_timeout(200); print('watch rows',pg.locator('#m-table tbody tr').count())
    pg.click('#m-seg button[data-m=ALL]'); pg.wait_for_timeout(200)
    pg.locator('a.sym').nth(3).click(); pg.wait_for_timeout(700); print('stock',pg.inner_text('#st-title'),pg.inner_text('#st-px'))
    for r in ['21','690']: pg.click(f'#st-range button[data-r="{r}"]'); pg.wait_for_timeout(200)
    pg.check('#st-bb'); 
    for v in ['macd','vol','rsi']: pg.select_option('#st-lower',v); pg.wait_for_timeout(200)
    print(pg.inner_text('#st-lownote'))
    box=pg.locator('#st-chart').bounding_box(); pg.mouse.move(box['x']+300,box['y']+100); pg.wait_for_timeout(100); print('tip',pg.inner_text('#st-tip')[:40].replace('\n',' '))
    pg.screenshot(path='/tmp/stock.png')
    pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.click('#st-go-dca'); pg.wait_for_timeout(700); print('dca',pg.input_value('#dca-symbol'), pg.inner_text('#dca-cards').replace('\n',' | ')[:300])
    pg.select_option('#dca-symbol','SIM0050'); pg.wait_for_timeout(300); print('dca 0050', pg.inner_text('#dca-cards').replace('\n',' | ')[:300], 'buys',pg.locator('#dca-table tbody tr').count())
    pg.screenshot(path='/tmp/dca.png')
    pg.goto(base+'#/learn'); pg.wait_for_timeout(800)
    print('lessons',pg.locator('details.lesson').count()); print(pg.locator('details.lesson p.ex').first.inner_text())
    d=pg.locator('details.lesson').first
    d.locator('button.opt[data-q="0"][data-o="0"]').click(); print('fb wrong',pg.inner_text('#fb-returns-0'))
    d.locator('button.opt[data-q="0"][data-o="1"]').click(); d.locator('button.opt[data-q="1"][data-o="1"]').click(); pg.wait_for_timeout(900)
    print('progress',pg.inner_text('#ln-prog'))
    # print all examples
    for k in range(8):
        pg.locator('details.lesson summary').nth(k).click() if k>0 else None
    print([x[:90] for x in pg.locator('p.ex').all_inner_texts()])
    pg.screenshot(path='/tmp/learn.png')
    for hh in ['home','markets','stock','dca','learn','paper','check','strategy']:
        pg.goto(base+'#/'+hh); pg.wait_for_timeout(500); print(hh,len(re.findall(r'[㐀-鿿]',pg.inner_text('main'))),end='; ')
    print()
    pg.select_option('#lang-select','zh-TW'); pg.goto(base+'#/learn'); pg.wait_for_timeout(600); print('zh lesson',pg.locator('details.lesson summary').first.inner_text()); pg.select_option('#lang-select','en')
    ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); m=ctx.new_page(); m.on('pageerror',lambda e: errs.append(str(e)))
    for hh in ['stock','dca','learn']:
        m.goto(base+'#/'+hh); m.wait_for_timeout(900); print('phone',hh,m.evaluate('document.documentElement.scrollWidth'))
        m.screenshot(path=f'/tmp/ph-{hh}.png')
    print('errors',errs); b.close()
srv.shutdown()
