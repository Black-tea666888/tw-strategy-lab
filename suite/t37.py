import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8673'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':800}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')")
  pg.goto('http://localhost:8673/#/home'); pg.wait_for_timeout(1500)
  print('loadbar', pg.get_attribute('#loadbar','class'))
  pg.fill('#nl-home-in','KD 黃金交叉買進，死亡交叉賣出'); pg.press('#nl-home-in','Enter'); pg.wait_for_timeout(1000)
  pg.goto('http://localhost:8673/#/home'); pg.wait_for_timeout(1000)
  print('recent chip', pg.locator('#nl-home-chips button.recent').count(), pg.locator('#nl-home-chips button.recent').first.inner_text())
  pg.keyboard.press('Control+k'); pg.wait_for_timeout(200); print('palette first group', pg.locator('.cmd-g').first.inner_text()); pg.keyboard.press('Escape')
  print('nav right', pg.evaluate("Math.round(document.querySelector('nav.main').lastElementChild.getBoundingClientRect().right)"), pg.evaluate("document.querySelector('nav.main').getBoundingClientRect().right|0"))
  f=b.new_page(); f.route('**/gstatic.com/**',lambda r:r.abort()); f.on('pageerror',lambda e:errs.append(str(e)))
  f.route('**/data/index.json',lambda r:r.fulfill(status=500,body='x')); f.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  f.goto('http://localhost:8673/#/home'); f.wait_for_timeout(1500); print('fail toast', f.inner_text('#toasts'))
  f.unroute('**/data/index.json'); f.click('#toasts button'); f.wait_for_timeout(1500); print('after retry tape', f.locator('.tape a').count()>3, f.get_attribute('#loadbar','class'))
  b.close()
finally: srv.kill()
print('errs',errs)
