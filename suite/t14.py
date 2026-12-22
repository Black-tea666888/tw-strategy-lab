import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8777),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); ctx=b.new_context(viewport={'width':1440,'height':1000}); pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
    base='http://127.0.0.1:8777/index.html'
    pg.goto(base+'#/analyze'); pg.wait_for_timeout(1800)
    print('sym',pg.input_value('#an-symbol'))
    box=pg.locator('#an-chart').bounding_box()
    # drag across a region near the right side (recent fall)
    x0=box['x']+box['width']*0.55; x1=box['x']+box['width']*0.85; y=box['y']+150
    pg.mouse.move(x0,y); pg.mouse.down(); pg.mouse.move(x1,y,steps=8); pg.mouse.up(); pg.wait_for_timeout(800)
    print(pg.inner_text('#an-title'))
    print(pg.inner_text('#an-cards').replace('\n',' | '))
    print('FINDINGS:\n'+pg.inner_text('#an-find'))
    print('flows visible',pg.is_visible('#an-flows-box'), pg.inner_text('#an-flows-cards').replace('\n',' | ') if pg.is_visible('#an-flows-box') else '')
    print(pg.inner_text('#an-flows-note') if pg.is_visible('#an-flows-box') else '')
    print('SIG',pg.inner_text('#an-sig')); print(pg.inner_text('#an-hist-cards').replace('\n',' | ')); print('hist rows',pg.locator('#an-hist tbody tr').count())
    pg.screenshot(path='/tmp/an.png',full_page=True)
    pg.click('#an-strat'); pg.wait_for_timeout(800); print('builder',pg.evaluate('location.hash'),pg.inner_text('#bd-plain')[:200]); print(pg.inner_text('#bd-cards').replace('\n',' | ')[:200])
    pg.goto(base+'#/analyze'); pg.wait_for_timeout(500)
    pg.select_option('#an-symbol','SIM2001'); pg.click('#an-quick button[data-q="20"]'); pg.wait_for_timeout(500); print('2330',pg.inner_text('#an-title'),'flows',pg.is_visible('#an-flows-box'))
    print('cjk',len(re.findall(r'[㐀-鿿]',pg.inner_text('main'))))
    pg.select_option('#lang-select','zh-TW'); pg.goto(base+'#/analyze'); pg.wait_for_timeout(800); pg.select_option('#an-symbol','SIMIDX'); pg.click('#an-quick button[data-q="20"]'); pg.wait_for_timeout(600); print('ZH:\n'+pg.inner_text('#an-find')); pg.screenshot(path='/tmp/an-zh.png'); pg.select_option('#lang-select','en')
    m=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True).new_page(); m.on('pageerror',lambda e: errs.append(str(e)))
    m.goto(base+'#/analyze'); m.wait_for_timeout(1500); m.click('#an-quick button[data-q="20"]'); m.wait_for_timeout(500); print('phone sw',m.evaluate('document.documentElement.scrollWidth')); m.screenshot(path='/tmp/an-ph.png')
    print('errors',errs); b.close()
srv.shutdown()
