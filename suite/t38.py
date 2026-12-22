import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8675'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')")
  pg.goto('http://localhost:8675/#/builder'); pg.wait_for_timeout(1500)
  pg.fill('#nl-in','月線站上季線買進，死亡交叉賣出，停損 8%'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(3500)
  print(pg.inner_text('#bd-ins'))
  pg.click('#bd-ins .ins.go >> nth=0'); pg.wait_for_timeout(600); print('on', pg.locator('#bd-ins .ins.on').count())
  pg.evaluate("document.getElementById('bd-ins').scrollIntoView({block:'start'})"); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/ins.png')
  e=b.new_page(); e.route('**/gstatic.com/**',lambda r:r.abort()); e.add_init_script("localStorage.setItem('twlab-lang','en')"); e.on('pageerror',lambda x:errs.append(str(x)))
  e.goto('http://localhost:8675/#/builder'); e.wait_for_timeout(2500); print('EN:', e.inner_text('#bd-ins')[:300])
  b.close()
finally: srv.kill()
print('errs',errs)
