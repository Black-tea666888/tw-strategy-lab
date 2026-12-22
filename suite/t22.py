import sys,subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8622'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(1)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':800},accept_downloads=True)
  pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.route('**/workers.dev/**',lambda r:r.fulfill(status=200,content_type='application/json',body='{"answer":"ok"}'))
  pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8622/#/builder'); pg.wait_for_timeout(1500)
  pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.select_option('#bd-preset','0'); pg.wait_for_timeout(600)
  assert not pg.is_hidden('#bd-live'), 'live hidden during replay'
  pg.wait_for_timeout(4000); pg.click('#bd-replay'); pg.wait_for_timeout(500); assert '%' in pg.inner_text('#bd-live')
  pg.goto('http://localhost:8622/#/check'); pg.wait_for_timeout(1200); pg.click('#k-run'); pg.wait_for_timeout(1500)
  assert pg.is_visible('#k-share'); 
  with pg.expect_download() as d: pg.click('#k-share')
  path=d.value.path(); import os; assert os.path.getsize(path)>20000, os.path.getsize(path)
  pg.goto('http://localhost:8622/#/tour'); pg.wait_for_timeout(1500)
  assert pg.is_visible('#tour'); assert len(pg.inner_text('#tour-cap'))>5
  pg.wait_for_timeout(40000); print('hash mid', pg.evaluate('location.hash'))
  pg.wait_for_timeout(15000); print('hash end', pg.evaluate('location.hash'), pg.is_visible('#tour'))
  pg.goto('http://localhost:8622/#/tour'); pg.wait_for_timeout(1500); pg.click('#tour-stop'); pg.wait_for_timeout(500); assert not pg.is_visible('#tour')
  # english mode no CJK in new strings; zh-TW translated
  pg.goto('http://localhost:8622/#/home'); pg.wait_for_timeout(800); print(pg.inner_text('a.demo'))
  m=p.chromium.launch().new_page(viewport={'width':390,'height':844}); m.goto('http://localhost:8622/#/tour'); m.wait_for_timeout(2000); bx=m.locator('#tour').bounding_box(); assert bx['width']<=390, bx
  b.close()
finally: srv.kill()
print('errs',errs); sys.exit(1 if errs else 0)
