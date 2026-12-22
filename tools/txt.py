import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8697'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':1280,'height':900}); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:print('ERR',e))
  pg.goto('http://localhost:8697/#/home'); pg.wait_for_timeout(2000)
  for h in ['home','builder','check','markets','paper','dca','stock','analyze','signals','alerts','sizer','challenge','strategy','portfolio','compare','optimize','robust']:
   pg.evaluate("location.hash='#/%s'"%h); pg.wait_for_timeout(900)
   pg.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)")
   if h=='builder': pg.click('#bk-run'); pg.wait_for_timeout(1200); pg.click('#bt-run'); pg.wait_for_timeout(1200); pg.click('#bs-run'); pg.wait_for_timeout(1500)
   if h=='robust': pg.click('#r-run'); pg.wait_for_timeout(1200)
   t=pg.inner_text('.page.on'); t=re.sub(r'\n\s*\n+','\n',t); L=[]
   for x in t.split('\n'):
     x=x.strip()
     if x and not re.fullmatch(r'[-+\d.,%/\s:—▲▼TWD]*',x) and not re.search(r'^\d{4}-\d\d|^SIM\d{4}|\t.*\t.*\t',x): L.append(x[:130])
   print('##',h); print(' | '.join(dict.fromkeys(L))[:2600])
finally: srv.kill()
