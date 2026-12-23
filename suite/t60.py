# Comfort on a phone: back returns to the same place, inputs do not zoom, number pad, star is easy to hit, dock leaves while typing.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8622'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  Y=lambda:pg.evaluate('Math.round(scrollY)'); sc=lambda y:(pg.evaluate("y=>scrollTo({top:y,behavior:'instant'})",y),pg.wait_for_timeout(150))
  pg.goto('http://localhost:8622/#/markets'); pg.wait_for_timeout(1800); sc(620)
  pg.evaluate("document.querySelector('#mk-table a, .page.on table a')?.click()"); pg.wait_for_timeout(600)
  if '#/stock' not in pg.url: pg.evaluate("location.hash='#/stock'"); pg.wait_for_timeout(600)
  ok('new page starts at the top',Y()==0); sc(900); pg.evaluate("location.hash='#/builder'"); pg.wait_for_timeout(700); ok('and again',Y()==0)
  pg.go_back(); pg.wait_for_timeout(800); ok('back to the stock page, same place',abs(Y()-900)<3,Y()); pg.go_back(); pg.wait_for_timeout(800); ok('back to the list, same place',abs(Y()-620)<3,Y())
  pg.go_forward(); pg.wait_for_timeout(800); ok('forward too',abs(Y()-900)<3,Y())
  pg.evaluate("location.hash='#/markets'"); pg.wait_for_timeout(600); ok('a fresh visit starts at the top',Y()==0)
  st=pg.locator('.page.on button.star').first; st.scroll_into_view_if_needed(); q=st.bounding_box(); hit=pg.evaluate("([x,y])=>!!document.elementFromPoint(x,y).closest('button.star')",[q['x']+q['width']/2,q['y']-7]); ok('star can be hit just outside',hit)
  bad=[]
  for h in ('home','builder','markets','analyze','paper','alerts','sizer','dca','strategy'):
      pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(400); pg.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); pg.wait_for_timeout(150)
      bad+=pg.evaluate("[...document.querySelectorAll('.page.on input[type=text],.page.on input[type=number]')].filter(e=>e.offsetWidth&&parseFloat(getComputedStyle(e).fontSize)<16).map(e=>e.id)"); ok(h+' no sideways scroll',pg.evaluate('document.documentElement.scrollWidth')<=390)
  ok('no input zooms',not bad,bad)
  pg.evaluate("location.hash='#/sizer'"); pg.wait_for_timeout(500); ok('number pad',pg.get_attribute('#sz-entry','inputmode')=='decimal' and pg.get_attribute('#dca-amt','inputmode')=='numeric')
  op=lambda:float(pg.evaluate("getComputedStyle(document.getElementById('tabbar')).opacity")); pg.tap('#sz-entry'); pg.wait_for_timeout(500); ok('dock leaves while typing',op()==0); pg.evaluate("document.activeElement.blur()"); pg.wait_for_timeout(500); ok('and returns',op()==1); b.close()
finally: srv.kill()
print('errs',errs)
