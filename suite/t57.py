# Empty lists stay hidden until there is something to show; signal colors follow the local convention.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8619'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
  v=pg.is_visible; pg.goto('http://localhost:8619/#/paper'); pg.wait_for_timeout(1800)
  ok('paper starts with an invitation',v('#pt-empty') and not v('#pt-pos') and not v('#pt-fills') and not v('#pt-csv')); pg.screenshot(path='/tmp/p57.png',full_page=True)
  pg.click('#pt-submit'); pg.click('#pt-ok'); pg.wait_for_timeout(200); ok('lists appear after the first order',not v('#pt-empty') and v('#pt-pos') and v('#pt-fills') and v('#pt-csv') and not v('#pt-open'))
  pg.click('#pt-reset'); pg.wait_for_timeout(300); ok('and go away after a reset',v('#pt-empty') and not v('#pt-pos'))
  pg.evaluate("location.hash='#/alerts'"); pg.wait_for_timeout(500); ok('alerts start empty',v('#al-empty') and not v('#al-list') and not v('#al-hit') and not v('#al-clear'))
  pg.fill('#al-val','999999'); pg.locator('.page.on button.primary').first.click(); pg.wait_for_timeout(300); ok('alert listed',v('#al-list') and not v('#al-empty'))
  pg.evaluate("location.hash='#/stock'"); pg.wait_for_timeout(600); q=pg.evaluate("(()=>{const e=document.querySelector('.sig[data-low=ma] .ss');return [e.className,getComputedStyle(e).color]})()"); ok('rising is red in Taiwan',('pos' in q[0])==(q[1]=='rgb(255, 107, 107)') ,q)
  pg.evaluate("location.hash='#/challenge'"); pg.wait_for_timeout(500); pg.screenshot(path='/tmp/c57.png',full_page=True); b.close()
finally: srv.kill()
print('errs',errs)
