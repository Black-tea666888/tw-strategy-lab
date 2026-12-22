import subprocess,time,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8632'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for lang in ['zh-TW','en','zh-CN']:
    pg=b.new_page(viewport={'width':1280,'height':800}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('twlab-lang','%s')"%lang)
    pg.goto('http://localhost:8632/#/home'); pg.wait_for_timeout(1500)
    n=pg.locator('#nl-home-chips button').count()
    for i in range(n):
      pg.goto('http://localhost:8632/#/home'); pg.wait_for_timeout(700)
      pg.locator('#nl-home-chips button').nth(i).click(); pg.wait_for_timeout(900)
      print(lang,i,pg.evaluate('location.hash'),pg.inner_text('#nl-msg')[:30],'|',pg.inner_text('#bd-plain')[:90] if pg.locator('#bd-plain').count() else '')
    pg.goto('http://localhost:8632/#/builder'); pg.wait_for_timeout(600); pg.fill('#nl-in','KD 黃金交叉'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(300); print('bad:',pg.inner_text('#nl-msg'))
    if lang=='en':
      txt=pg.evaluate("document.body.innerText"); import re; cj=re.findall(r'[一-鿿]+',txt); print('CJK in en:',set(cj))
  pg=b.new_page(viewport={'width':390,'height':844}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8632/#/home'); pg.wait_for_timeout(1500); pg.screenshot(path='/tmp/m1.png'); print('sw',pg.evaluate('document.documentElement.scrollWidth'))
  b.close()
finally: srv.kill()
print('errs',errs)
