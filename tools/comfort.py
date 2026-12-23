# Comfort audit on a phone: back keeps the place, no iOS zoom on inputs, keypad type, small tap targets.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8659'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort())
  pg.goto('http://localhost:8659/#/markets'); pg.wait_for_timeout(2000); pg.evaluate("scrollTo({top:700,behavior:'instant'})"); pg.wait_for_timeout(200); y=pg.evaluate('scrollY'); pg.evaluate("location.hash='#/stock'"); pg.wait_for_timeout(700); y2=pg.evaluate('scrollY'); pg.go_back(); pg.wait_for_timeout(900); print('back: before',y,'stock page',y2,'after back',pg.evaluate('scrollY'))
  seen=set()
  for h in ('home','builder','check','markets','stock','analyze','paper','challenge','signals','alerts','sizer','dca','learn','strategy','portfolio','compare','optimize','robust','methods'):
      pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(500); pg.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); pg.wait_for_timeout(200)
      r=pg.evaluate("""()=>{const o=[];document.querySelectorAll('.page.on input,.page.on button,.page.on a,.page.on summary,.page.on select,header button,#tabbar a').forEach(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(!r.width||s.visibility=='hidden')return;const n=(e.id||e.className||e.textContent.slice(0,14))+'';
        if(e.tagName=='INPUT'){if(['text','number','email','search','date'].includes(e.type)){if(parseFloat(s.fontSize)<16)o.push('ZOOM '+n+' '+s.fontSize);if(e.type=='number'&&!e.inputMode)o.push('KEYPAD '+n)}else return}
        const lab=e.closest('label');if(r.height<36&&!lab&&e.type!='number'&&!(e.tagName=='A'&&e.closest('p,td,li')))o.push('SMALL '+n+' '+Math.round(r.width)+'x'+Math.round(r.height))});return o}""")
      n=[x for x in r if x not in seen]; seen|=set(n)
      if n: print(h,n)
  b.close()
finally: srv.kill()
