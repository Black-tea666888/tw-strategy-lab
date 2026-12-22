import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8649'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8649/#/signals'); pg.wait_for_timeout(1500)
  pg.select_option('#sg-strategy','builder'); pg.wait_for_timeout(500); print('direct:',pg.inner_text('#sg-rule')[:60], pg.locator('#sg-table tbody tr').count())
  pg.goto('http://localhost:8649/#/builder'); pg.wait_for_timeout(800)
  pg.fill('#nl-in','KD 黃金交叉買進，死亡交叉賣出'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1000)
  pg.click('#bd-to-sg'); pg.wait_for_timeout(1000); print(pg.evaluate('location.hash'), pg.input_value('#sg-strategy'), pg.inner_text('#sg-rule')[:60], pg.locator('#sg-table tbody tr').count(), pg.is_hidden('#sg-a-wrap'))
  pg.select_option('#sg-strategy','sma'); pg.wait_for_timeout(400); print('sma back', pg.is_hidden('#sg-rule'), pg.is_visible('#sg-a-wrap'))
  b.close()
finally: srv.kill()
print('errs',errs)
