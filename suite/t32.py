import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8660'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8660/#/check'); pg.wait_for_timeout(1500)
  pg.select_option('#k-strategy','builder'); pg.wait_for_timeout(200); print('sliders hidden', pg.is_hidden('#k-a-wrap'), pg.is_hidden('#k-b-wrap'))
  pg.click('#k-run'); pg.wait_for_timeout(2000); print(pg.evaluate('location.hash'), pg.inner_text('#bk-grade'), pg.locator('#bk-tests .test').count())
  pg.goto('http://localhost:8660/#/check'); pg.wait_for_timeout(800); pg.select_option('#k-strategy','sma'); pg.wait_for_timeout(200); print('sma sliders', pg.is_visible('#k-a-wrap'), pg.is_visible('#k-b-wrap'))
  pg.click('#k-run'); pg.wait_for_timeout(1500); print('sma grade', pg.inner_text('#k-grade'))
  b.close()
finally: srv.kill()
print('errs',errs)
