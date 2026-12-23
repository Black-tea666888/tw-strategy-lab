# Slow phone (6x CPU slowdown): time to switch to every page, and longest freeze while dragging a slider or typing.
import subprocess,time,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8655'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=2); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:print('ERR',e))
  pg.goto('http://localhost:8655/#/home'); pg.wait_for_timeout(2500)
  cdp=c.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate',{'rate':6})
  pg.evaluate("window.__lt=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__lt.push(e.duration))).observe({entryTypes:['longtask']})")
  for h in ('builder','check','markets','stock','analyze','paper','challenge','signals','alerts','sizer','dca','learn','strategy','portfolio','compare','optimize','robust','methods','home'):
      pg.evaluate("__lt.length=0"); 
      d=pg.evaluate("h=>new Promise(r=>{const t=performance.now();location.hash='#/'+h;addEventListener('hashchange',()=>requestAnimationFrame(()=>setTimeout(()=>r(performance.now()-t),0)),{once:true})})",h); pg.wait_for_timeout(900)
      print('%-10s switch %5.0f ms  longest freeze %5.0f'%(h,d,pg.evaluate("Math.max(0,...__lt)")))
  for h,ids in (('strategy',['s-a','s-stop']),('portfolio',['p-a']),('robust',['r-a']),('signals',['sg-a']),('check',['k-a']),('builder',['bd-stop'])):
      pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(1500)
      for i in ids:
          pg.evaluate("__lt.length=0")
          r=pg.evaluate("""i=>new Promise(done=>{const e=document.getElementById(i);let k=0,w=0;const f=()=>{if(k++>12){done(w);return}const t=performance.now();e.value=+e.min+(+e.max-e.min)*k/14;e.dispatchEvent(new Event('input',{bubbles:true}));requestAnimationFrame(()=>setTimeout(()=>{w=Math.max(w,performance.now()-t);f()},0))};f()})""",i)
          print('drag %-9s worst step %5.0f ms'%(i,r))
  b.close()
finally: srv.kill()
