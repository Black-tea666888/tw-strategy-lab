import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8659'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  pg.goto('http://localhost:8659/#/builder'); pg.wait_for_timeout(1500)
  pg.fill('#nl-in','KD 黃金交叉買進，死亡交叉賣出'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(1000)
  pg.click('#bd-to-al'); pg.wait_for_timeout(800)
  print(pg.evaluate('location.hash'), pg.input_value('#al-type'), pg.input_value('#al-symbol'), pg.is_hidden('#al-val-wrap'), pg.inner_text('#al-msg'))
  pg.click('#al-add'); pg.wait_for_timeout(500); print('list:', pg.inner_text('#al-list')[:200].replace('\n',' | '))
  # simulate: set alert date back so it fires on reload
  pg.evaluate("(()=>{const k=Object.keys(localStorage).find(x=>x.indexOf('alert')>=0);const o=JSON.parse(localStorage.getItem(k));o.list.forEach(a=>a.date='2026-01-01');localStorage.setItem(k,JSON.stringify(o));})()")
  pg.reload(); pg.wait_for_timeout(1500); print('hit:', pg.inner_text('#al-hit')[:200].replace('\n',' | '), 'badge', pg.inner_text('#al-badge'))
  pg.select_option('#al-type','above'); pg.wait_for_timeout(200); print('val visible', pg.is_visible('#al-val-wrap'))
  b.close()
finally: srv.kill()
print('errs',errs)
srv=subprocess.Popen(['python3','-m','http.server','8663'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); ctx=b.new_context(permissions=['notifications']); pg=ctx.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');window.__n=[];window.Notification=class{constructor(t,o){window.__n.push(t+'|'+o.body)}static get permission(){return 'granted'}static requestPermission(){return Promise.resolve('granted')}}")
  pg.goto('http://localhost:8663/#/alerts'); pg.wait_for_timeout(1200); print('notify msg', pg.inner_text('#al-notify-msg'), pg.is_hidden('#al-notify'))
  pg.evaluate("document.getElementById('al-type').value='above'"); pg.fill('#al-val','1'); pg.click('#al-add'); pg.wait_for_timeout(300)
  pg.evaluate("(()=>{const k=Object.keys(localStorage).find(x=>x.indexOf('alert')>=0);const o=JSON.parse(localStorage.getItem(k));o.list.forEach(a=>a.date='2026-01-01');localStorage.setItem(k,JSON.stringify(o));})()")
  pg.reload(); pg.wait_for_timeout(1500); print('notifications', pg.evaluate('window.__n'))
  b.close()
finally: srv.kill()
print('errs',errs)
