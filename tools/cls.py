import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8613'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for w in (390,1280):
   for h in ('home','markets','builder','check','paper','dca','stock','signals','strategy','portfolio','compare','optimize','robust','analyze'):
    c=b.new_context(locale='zh-TW',viewport={'width':w,'height':844},is_mobile=w<500,service_workers='block'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); s=c.new_cdp_session(pg); s.send('Emulation.setCPUThrottlingRate',{'rate':4}); s.send('Network.enable'); s.send('Network.emulateNetworkConditions',{'offline':False,'latency':80,'downloadThroughput':10e6/8,'uploadThroughput':3e6/8})
    pg.add_init_script("window.__s=[];new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__s.push([+e.value.toFixed(3),Math.round(e.startTime),e.sources.slice(0,3).map(x=>x.node&&((x.node.id||x.node.className||x.node.tagName||x.node.nodeName)+'')+':'+Math.round(x.previousRect.top)+'>'+Math.round(x.currentRect.top)).join(' ')])})).observe({type:'layout-shift',buffered:true})")
    pg.goto('http://localhost:8613/#/'+h); pg.wait_for_timeout(3000); r=pg.evaluate("__s"); t=sum(x[0] for x in r)
    if t>.02: print(w,h,round(t,3),[x for x in r if x[0]>.01][:5])
    c.close()
finally: srv.kill()
