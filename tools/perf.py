import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8612'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for h in ('home','builder','markets','stock'):
   c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True,service_workers='block'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); s=c.new_cdp_session(pg); s.send('Emulation.setCPUThrottlingRate',{'rate':4}); s.send('Network.enable'); s.send('Network.emulateNetworkConditions',{'offline':False,'latency':80,'downloadThroughput':10e6/8,'uploadThroughput':3e6/8})
   pg.add_init_script("window.__l=[];window.__c=0;window.__p=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>__l.push([Math.round(e.startTime),Math.round(e.duration)]))).observe({type:'longtask',buffered:true});new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__c+=e.value})).observe({type:'layout-shift',buffered:true});new PerformanceObserver(l=>l.getEntries().forEach(e=>__p.push([Math.round(e.startTime),e.size,(e.element||{}).id||(e.element||{}).className]))).observe({type:'largest-contentful-paint',buffered:true})")
   pg.goto('http://localhost:8612/#/'+h); pg.wait_for_timeout(5000)
   print(h,pg.evaluate("({fcp:Math.round(performance.getEntriesByName('first-contentful-paint')[0].startTime),lcp:__p,long:__l,cls:+__c.toFixed(3),res:performance.getEntriesByType('resource').map(r=>r.name.split('/').pop()+' '+Math.round(r.startTime)+'-'+Math.round(r.responseEnd)+' '+Math.round(r.transferSize/1024)+'k').slice(0,24),dcl:Math.round(performance.timing.domContentLoadedEventEnd-performance.timing.navigationStart)})")); c.close()
finally: srv.kill()
