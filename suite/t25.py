import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8645'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8645/#/builder'); pg.wait_for_timeout(1500)
  for s in ['爆量且站上月線買進，跌破月線賣出','KD 黃金交叉買進，死亡交叉賣出','KD 超賣買進，超買賣出']:
    pg.fill('#nl-in',s); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1500)
    print(s,'| sym',pg.input_value('#bd-symbol'),'| msg',pg.inner_text('#bd-msg'),'|',pg.inner_text('#bd-plain')[:80],'| trades',pg.inner_text('#bd-cards')[:200].replace('\n',' '))
  pg.select_option('#bd-symbol', index=0); pg.wait_for_timeout(800); pg.fill('#nl-in','爆量買進，量縮賣出'); 
  b.close()
finally: srv.kill()
print('errs',errs)
srv=subprocess.Popen(['python3','-m','http.server','8646'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8646/#/builder'); pg.wait_for_timeout(1500)
  pg.fill('#nl-in','月線站上季線買進，死亡交叉賣出'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1200)
  t0=time.time(); pg.click('#bk-run'); pg.wait_for_timeout(1500); print('check ms',round((time.time()-t0)*1000-1500))
  print(pg.inner_text('#bk-grade'), pg.inner_text('#bk-verdict'), pg.locator('#bk-tests .test').count())
  pg.screenshot(path='/tmp/bk.png')
  pg.fill('#nl-in','RSI 跌破 30 買進'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(800); print('cleared', pg.locator('#bk-tests .test').count())
  b.close()
finally: srv.kill()
print('errs',errs)
