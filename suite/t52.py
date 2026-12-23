# Every example in the sentence guide builds a complete strategy, in all three languages.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8608'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]; R={}
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','zh-CN','en-US'):
   c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto('http://localhost:8608/#/builder'); pg.wait_for_timeout(2200)
   pg.evaluate("document.getElementById('nl-guide').closest('details').open=true"); n=pg.locator('#nl-guide button').count(); print(loc,n)
   if n!=11: errs.append('count')
   for i in range(n):
    q=pg.locator('#nl-guide button').nth(i); t=q.inner_text(); q.click(); pg.wait_for_timeout(500); m=pg.inner_text('#nl-msg'); w='warn' in pg.get_attribute('#nl-msg','class') or 'bad' in pg.get_attribute('#nl-msg','class'); pl=pg.inner_text('#bd-plain'); pg.evaluate("document.getElementById('bd-deep').open=true"); pg.wait_for_timeout(120); tr=pg.evaluate("document.querySelectorAll('#bd-trades tbody tr').length")
    st=pg.evaluate("['bd-stop','bd-tp','bd-trail','bd-hold'].map(i=>+document.getElementById(i).value).join()"); key=(tr,st,pg.inner_text('#bd-money')[-40:] if 0 else '')
    R.setdefault(i,[]).append((tr,st))
    if w or tr<1: errs.append(t+' '+m); print('BAD',t,m,tr)
    if loc=='zh-TW': print(' ',t,'=>',pl,st,tr)
   if loc=='zh-TW': pg.evaluate("scrollTo(0,0)"); pg.screenshot(path='/tmp/gd.png',full_page=True)
   c.close()
  for i,v in R.items():
   if len(set(v))>1: errs.append('languages differ %d %s'%(i,v))
  b.close()
finally: srv.kill()
print('errs',errs)
