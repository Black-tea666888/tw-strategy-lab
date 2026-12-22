import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8664'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')")
  pg.goto('http://localhost:8664/#/home'); pg.wait_for_timeout(1500)
  pg.type('#nl-home-in','月線站上', delay=40); pg.wait_for_timeout(500); print('partial:', pg.inner_text('#nl-home-live')[:60])
  pg.type('#nl-home-in','季線買進，停損 8%', delay=40); pg.wait_for_timeout(600); print('full:', pg.inner_text('#nl-home-live').replace('\n',' | '))
  pg.screenshot(path='/tmp/live.png', clip={'x':0,'y':80,'width':1440,'height':500})
  pg.goto('http://localhost:8664/#/builder'); pg.wait_for_timeout(800); pg.type('#nl-in','RSI 跌破 30 買進', delay=20); pg.wait_for_timeout(500); print('builder:', pg.inner_text('#nl-live').replace('\n',' | '))
  b.close()
finally: srv.kill()
print('errs',errs)
