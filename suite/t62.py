# "Find better settings" works for any numbers the rule can hold, including very small and extreme ones.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8624'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(locale='en-US',viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto('http://localhost:8624/#/builder'); pg.wait_for_timeout(1500)
  for tx in ('Buy when RSI falls below 30, sell above 70','Buy when price crosses above the 20-day MA, sell when price falls below the 60-day MA'):
   pg.fill('#nl-in',tx); pg.press('#nl-in','Enter'); pg.wait_for_timeout(700); pg.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)")
   N=pg.locator('#bd-entry input.bd-n:visible, #bd-exit input.bd-n:visible').count()
   for v in ('0','1','2','3','12.5','99','100','250','400'):
    for i in range(N):
      e=pg.locator('#bd-entry input.bd-n:visible, #bd-exit input.bd-n:visible').nth(i); old=e.input_value(); e.fill(v); e.dispatch_event('change'); pg.wait_for_timeout(30); k=len(errs)
      pg.evaluate("document.getElementById('bt-sum').textContent='';document.getElementById('bt-map').innerHTML=''"); valid=pg.evaluate("!document.querySelector('#bd-msg').textContent"); pg.evaluate("document.getElementById('bt-run').click()"); s=pg.inner_text('#bt-sum'); me=pg.locator('#bt-map button.me').count()
      ok(f'{tx[:14]} field {i} = {v}',len(errs)==k and (me==1 and len(s)>20 or 'no number' in s or not s and me==0),(me,s[:60].replace(chr(10),' '))); e.fill(old); e.dispatch_event('change')
  b.close()
finally: srv.kill()
print('errs',errs)
