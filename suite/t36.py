import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8666'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); m.route('**/gstatic.com/**',lambda r:r.abort()); m.on('pageerror',lambda e:errs.append(str(e)))
  m.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')")
  m.goto('http://localhost:8666/#/home'); m.wait_for_timeout(1500)
  print('tabbar', m.is_visible('#tabbar'), m.inner_text('#tabbar').replace('\n',' '))
  m.tap('#tabbar a[data-tab=builder]'); m.wait_for_timeout(600); print('hash', m.evaluate('location.hash'), m.get_attribute('#tabbar a[data-tab=builder]','aria-current'))
  m.tap('#nl-chips button >> nth=0'); m.wait_for_timeout(700); print('toast', m.inner_text('#toasts')); m.screenshot(path='/tmp/m_toast.png')
  fab=m.locator('#ai-fab').bounding_box(); tb=m.locator('#tabbar').bounding_box(); print('fab bottom',fab['y']+fab['height'],'tab top',tb['y'])
  (m.tap('#dock-tab') if m.evaluate("document.body.classList.contains('tuck')") else None,m.wait_for_timeout(450),m.tap('#tab-more')); m.wait_for_timeout(300); print('palette', m.is_visible('#cmd'))
  d=b.new_page(viewport={'width':1280,'height':800}); d.route('**/gstatic.com/**',lambda r:r.abort()); d.goto('http://localhost:8666/#/home'); d.wait_for_timeout(1000); print('desktop tabbar hidden', d.is_hidden('#tabbar'))
  b.close()
finally: srv.kill()
print('errs',errs)
