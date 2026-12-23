import subprocess,time,statistics as st
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8657'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
J="""i=>new Promise(done=>{const e=document.getElementById(i);let k=0,w=[];const f=()=>{if(k++>30)return done(w);const t=performance.now();e.value=+e.min+(+e.max-e.min)*k/32;e.dispatchEvent(new Event('input',{bubbles:true}));requestAnimationFrame(()=>setTimeout(()=>{w.push(performance.now()-t);f()},0))};f()})"""
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=2); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort())
  pg.goto('http://localhost:8657/#/strategy'); pg.wait_for_timeout(2500); cdp=c.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate',{'rate':6})
  for name,css in (('as is',''),('no charts','#s-chart{display:none}'),('no cards','#s-cards{display:none!important}'),('no blur','*{backdrop-filter:none!important;filter:none!important}'),('no shadow','*{box-shadow:none!important;text-shadow:none!important}'),('no bg','body,body:before,body:after,main{background:#000!important}'),('no anim','*,*:before,*:after{animation:none!important;transition:none!important}'),('no tabbar','#tabbar,#ask-fab,.fab{display:none!important}'),('as is','')):
      pg.evaluate("c=>{let s=document.getElementById('xx');if(!s){s=document.createElement('style');s.id='xx';document.head.append(s)}s.textContent=c}",css); pg.wait_for_timeout(500)
      w=sorted(pg.evaluate(J,'s-a')); pg.wait_for_timeout(400); print('%-10s median %4.0f  p90 %4.0f'%(name,st.median(w),w[int(len(w)*.9)]))
  b.close()
finally: srv.kill()
