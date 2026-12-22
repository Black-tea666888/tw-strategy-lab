import re,http.server,threading,functools
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8793),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); ctx=b.new_context(viewport={'width':1440,'height':1000},accept_downloads=True); pg=ctx.new_page(); pg.on('pageerror',lambda e: errs.append(str(e)))
    base='http://127.0.0.1:8793/index.html'
    pg.goto(base+'#/analyze'); pg.wait_for_timeout(1200)
    pg.click('#an-imp summary'); pg.fill('#imp-name','我的加權指數')
    pg.set_input_files('#imp-px','/tmp/px.csv'); pg.set_input_files('#imp-fl','/tmp/fl.csv')
    pg.click('#imp-go'); pg.wait_for_timeout(800); print('msg',pg.inner_text('#imp-msg')); print('sym',pg.input_value('#an-symbol'))
    pg.click('#an-quick button[data-q="20"]'); pg.wait_for_timeout(600)
    print(pg.inner_text('#an-title')); print('flows visible',pg.is_visible('#an-flows-box')); print(pg.inner_text('#an-flows-cards').replace('\n',' | ')); print(pg.inner_text('#an-flows-note'))
    print(pg.inner_text('#an-find')[:300])
    pg.screenshot(path='/tmp/imp.png',full_page=True)
    with pg.expect_download() as dl: pg.click('#imp-tpl')
    path=dl.value.path(); print('template',open(path,encoding='utf-8-sig').read().splitlines()[0])
    # import template (combined file, small -> should fail <60 days)
    pg.set_input_files('#imp-px',path); pg.set_input_files('#imp-fl',[]); pg.click('#imp-go'); pg.wait_for_timeout(300); print('tpl msg',pg.inner_text('#imp-msg'))
    pg.reload(); pg.wait_for_timeout(1500); pg.goto(base+'#/analyze'); pg.wait_for_timeout(500)
    print('persist options',[o for o in pg.eval_on_selector_all('#an-symbol option','e=>e.map(x=>x.textContent)') if 'MY' in o or '我的' in o])
    pg.goto(base+'#/builder'); pg.wait_for_timeout(600); print('builder has mine', any('MY:' in v for v in pg.eval_on_selector_all('#bd-symbol option','e=>e.map(x=>x.value)')))
    pg.goto(base+'#/analyze'); pg.wait_for_timeout(400); pg.click('#an-imp summary'); pg.click('#imp-del'); pg.wait_for_timeout(300); print(pg.inner_text('#imp-msg'),'remaining',[o for o in pg.eval_on_selector_all('#an-symbol option','e=>e.map(x=>x.value)') if o.startswith('MY:')])
    print('errors',errs); b.close()
srv.shutdown()
