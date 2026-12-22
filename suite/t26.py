import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8647'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8647/#/builder'); pg.wait_for_timeout(1500)
  pg.fill('#nl-in','月線站上季線買進，死亡交叉賣出'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1200)
  t0=time.time(); pg.click('#bs-run'); pg.wait_for_timeout(300); print('scan ms', round((time.time()-t0)*1000-300))
  print('rows',pg.locator('#bs-table tbody tr').count(), pg.inner_text('#bs-note'))
  pg.locator('#bs-table tbody tr').nth(2).click(); pg.wait_for_timeout(1200); print('sym now',pg.input_value('#bd-symbol'))
  pg.locator('#bs-table th').nth(1).click(); pg.wait_for_timeout(300)
  pg.evaluate("document.getElementById('bs-wrap').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/bs.png')
  pg.fill('#nl-in','爆量買進，量縮賣出'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1200); print('vol rows',pg.locator('#bs-table tbody tr').count(), pg.inner_text('#bs-note')[-30:])
  m=b.new_page(viewport={'width':390,'height':844}); m.add_init_script("localStorage.setItem('twlab-lang','zh-TW')"); m.route('**/gstatic.com/**',lambda r:r.abort())
  m.goto('http://localhost:8647/#/builder'); m.wait_for_timeout(1500); m.click('#bs-run'); m.click('#bk-run'); m.wait_for_timeout(1500); print('mobile sw',m.evaluate('document.documentElement.scrollWidth'))
  b.close()
finally: srv.kill()
print('errs',errs)
srv=subprocess.Popen(['python3','-m','http.server','8661'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8661/#/builder'); pg.wait_for_timeout(1500); pg.click('#bs-run'); pg.wait_for_timeout(500)
  print('port', pg.is_visible('#bs-port'), pg.inner_text('#bs-cards')[:120].replace('\n',' '))
  pg.evaluate("document.getElementById('bs-port').scrollIntoView()"); pg.wait_for_timeout(300); pg.screenshot(path='/tmp/port.png')
  b.close()
finally: srv.kill()
print('errs',errs)
