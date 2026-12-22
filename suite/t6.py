import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8766),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); pg=b.new_page(viewport={'width':1280,'height':1000})
    pg.on('pageerror',lambda e: errs.append(str(e)))
    base='http://127.0.0.1:8766/index.html'
    pg.goto(base+'#/check'); pg.wait_for_timeout(1200)
    print('symbol',pg.input_value('#k-symbol'))
    pg.click('#k-run'); pg.wait_for_timeout(800)
    print(pg.inner_text('#k-grade'),'|',pg.inner_text('#k-verdict'),'|',pg.inner_text('#k-meta'))
    print(pg.inner_text('#k-tests'))
    pg.screenshot(path='/tmp/k.png',full_page=True)
    for v in ['sim:0','sim:3']:
        pg.select_option('#k-symbol',v); pg.select_option('#k-strategy','momentum'); pg.click('#k-run'); pg.wait_for_timeout(500); print(v,pg.inner_text('#k-grade'))
    pg.click('#k-open'); pg.wait_for_timeout(500); print('hash',pg.evaluate('location.hash'),pg.input_value('#s-strategy'))
    for hh in ['home','check','strategy','portfolio','optimize','compare','robust','methods']:
        pg.goto(base+'#/'+hh); pg.wait_for_timeout(400); print(hh,'cjk',len(re.findall(r'[㐀-鿿]',pg.inner_text('main'))))
    pg.select_option('#lang-select','zh-TW'); pg.goto(base+'#/check'); pg.wait_for_timeout(600); pg.click('#k-run'); pg.wait_for_timeout(600); print('zh',pg.inner_text('#k-grade'),pg.inner_text('#k-verdict'))
    pg.select_option('#lang-select','en')
    print('errors',errs); b.close()
srv.shutdown()
