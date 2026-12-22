import json,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8797),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]; got={}
def handler(route):
    body=json.loads(route.request.post_data); got.update(body)
    route.fulfill(status=200, content_type='application/json', headers={'access-control-allow-origin':'*'}, body=json.dumps({'reply':'**分數 72** 表示大致穩健。\n- 樣本外表現下降\n- 成本加倍仍獲利'}))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox'])
    ctx=b.new_context(viewport={'width':1440,'height':950}); ctx.route('https://tsl-ai.example.workers.dev/**', handler)
    pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('http://127.0.0.1:8797/_aitest.html#/check'); pg.wait_for_timeout(1500); pg.click('#k-run'); pg.wait_for_timeout(800)
    pg.click('#ai-fab'); pg.wait_for_timeout(200); print('greeting:',pg.inner_text('#ai-log')[:60]); print('chips',pg.locator('#ai-chips button').count())
    pg.locator('#ai-chips button').first.click(); pg.wait_for_timeout(800)
    print('reply html:',pg.inner_html('#ai-log .ai-msg.model:last-child')[:160])
    print('context sent:',got.get('context','')[:400].replace('\n',' / '))
    pg.fill('#ai-in','那風險呢'); pg.press('#ai-in','Enter'); pg.wait_for_timeout(600); print('history len',len(got.get('history',[])))
    pg.screenshot(path='/tmp/ai-desk.png')
    pg2=b.new_context(viewport={'width':1440,'height':950}).new_page(); pg2.on('pageerror',lambda e: errs.append(str(e)))
    pg2.goto('http://127.0.0.1:8797/index.html#/home'); pg2.wait_for_timeout(1200); pg2.click('#ai-fab'); pg2.wait_for_timeout(200); pg2.fill('#ai-in','hi'); pg2.press('#ai-in','Enter'); pg2.wait_for_timeout(200); print('not configured:',pg2.inner_text('#ai-log').replace('\n',' | ')[:140])
    m=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); m.route('https://tsl-ai.example.workers.dev/**', handler); mp=m.new_page(); mp.on('pageerror',lambda e: errs.append(str(e)))
    mp.goto('http://127.0.0.1:8797/_aitest.html#/analyze'); mp.wait_for_timeout(1500); mp.click('#an-quick button[data-q="20"]'); mp.wait_for_timeout(400); mp.click('#ai-fab'); mp.wait_for_timeout(200); mp.locator('#ai-chips button').first.click(); mp.wait_for_timeout(700)
    print('phone sw',mp.evaluate('document.documentElement.scrollWidth'),'context has findings', 'RSI' in got.get('context','') or 'Volume' in got.get('context',''))
    mp.screenshot(path='/tmp/ai-phone.png')
    print('errors',errs); b.close()
srv.shutdown()
