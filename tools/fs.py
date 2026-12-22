import sys,subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8690'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for name,h,w,full in [x.split(',') for x in sys.argv[1:]]:
   mob=int(w)<500; pg=b.new_page(viewport={'width':int(w),'height':844 if mob else 900},is_mobile=mob,has_touch=mob); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:print('ERR',e))
   pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')"); pg.goto('http://localhost:8690/#/'+h); pg.wait_for_timeout(4300); pg.screenshot(path='/tmp/fs_%s.png'%name,full_page=full=='1'); print(name,pg.evaluate('document.documentElement.scrollHeight')); pg.close()
  b.close()
finally: srv.kill()
