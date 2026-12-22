import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8644'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8644/#/home'); pg.wait_for_timeout(1200)
  for L,probe in [('zh-CN',r'[一-鿿]'),('en',None),('zh-TW',r'[一-鿿]')]:
    pg.select_option('#lang-select',L)
    pg.wait_for_timeout(900); txt=pg.inner_text('main') if pg.locator('main').count() else pg.inner_text('body')
    ok = (not re.search(r'[一-鿿぀-ヿ؀-ۿ]',pg.inner_text('h1'))) if probe is None else bool(re.search(probe,pg.inner_text('h1')+pg.inner_text('.lead')))
    print(L,ok,pg.inner_text('h1')[:40])
  pg.evaluate("localStorage.setItem('twlab-lang','zh-CN')"); pg.reload(); pg.wait_for_timeout(1500); print('reload ko',pg.inner_text('h1')[:40])
  print('manifest',pg.evaluate("fetch('manifest.webmanifest').then(r=>r.json()).then(j=>j.icons.length)"))
  b.close()
finally: srv.kill()
print('errs',errs)
