import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8648'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for L in ['zh-TW','en']:
    pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('twlab-lang','%s')"%L)
    pg.goto('http://localhost:8648/#/home'); pg.wait_for_timeout(1500)
    tu=pg.evaluate("getComputedStyle(document.querySelector('.tape a .tu')).color")
    print(L,'tw-col',pg.evaluate("document.body.classList.contains('tw-col')"),'tape up',tu, pg.get_attribute('#col-btn','title'))
    pg.click('#col-btn'); pg.wait_for_timeout(200); print(' after toggle',pg.evaluate("document.body.classList.contains('tw-col')"))
    pg.goto('http://localhost:8648/#/analyze'); pg.wait_for_timeout(1200); print(' an-col',pg.input_value('#an-col'))
    pg.evaluate("const e=document.getElementById('an-col');e.value='asia';e.dispatchEvent(new Event('change'))"); pg.wait_for_timeout(200); print(' after an-col asia',pg.evaluate("document.body.classList.contains('tw-col')"))
  b.close()
finally: srv.kill()
print('errs',errs)
srv=subprocess.Popen(['python3','-m','http.server','8655'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
bad=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for L in ['en','zh-TW','ru']:
   for pgname in ['home','builder','analyze','signals','challenge']:
    mp=b.new_page(viewport={'width':360,'height':800},is_mobile=True,has_touch=True); mp.route('**/gstatic.com/**',lambda r:r.abort()); mp.add_init_script("localStorage.setItem('twlab-lang','%s')"%L)
    mp.goto('http://localhost:8655/#/'+pgname); mp.wait_for_timeout(1000); w=mp.evaluate('innerWidth')
    if w!=360: bad.append((L,pgname,w))
    mp.close()
  b.close()
finally: srv.kill()
print('mobile overflow',bad)
if bad: errs.append('overflow')
print('errs',errs)
