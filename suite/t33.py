import subprocess,time,os
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8662'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900},accept_downloads=True); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8662/#/builder'); pg.wait_for_timeout(1500)
  pg.fill('#nl-in','月線站上季線買進，死亡交叉賣出，停損 8%'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1200)
  pg.click('#bk-run'); pg.wait_for_timeout(1500)
  with pg.expect_download() as d: pg.click('#bk-share')
  d.value.save_as('/tmp/bkshare.png'); print('size',os.path.getsize('/tmp/bkshare.png'))
  pg.goto('http://localhost:8662/#/check'); pg.wait_for_timeout(1000); pg.click('#k-run'); pg.wait_for_timeout(1500)
  with pg.expect_download() as d: pg.click('#k-share')
  print('k size', os.path.getsize(d.value.path()))
  b.close()
finally: srv.kill()
print('errs',errs)
