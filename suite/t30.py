import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8658'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8658/#/learn'); pg.wait_for_timeout(2000)
  txt=pg.evaluate("document.querySelector('[data-page=learn]').textContent")
  print(pg.inner_text('#ln-prog'))
  for k in ['RSI 與 KD','成交量：有多少股換手','即時範例：SIM2001 的 RSI','20 日均量的']: print(k, k in txt)
  b.close()
finally: srv.kill()
print('errs',errs)
