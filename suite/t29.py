import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8656'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8656/#/builder'); pg.wait_for_timeout(1500)
  pg.fill('#nl-in','月線站上季線買進，死亡交叉賣出'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1200)
  pg.click('#vs-box summary'); pg.fill('#vs-in','RSI 跌破 30 買進，突破 70 賣出'); pg.press('#vs-in','Enter'); pg.wait_for_timeout(3500)
  print('rows',pg.locator('#vs-table tbody tr').count(), pg.inner_text('#vs-table')[:300].replace('\n',' | '))
  print('legend', pg.is_visible('#bd-leg-vs'))
  pg.evaluate("document.getElementById('vs-wrap').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/vs.png')
  pg.fill('#vs-in','xyz'); pg.press('#vs-in','Enter'); pg.wait_for_timeout(300); print('bad', pg.inner_text('#vs-msg'))
  pg.click('#vs-clear'); pg.wait_for_timeout(500); print('cleared', pg.is_hidden('#bd-leg-vs'), pg.is_hidden('#vs-wrap'))
  b.close()
finally: srv.kill()
print('errs',errs)
