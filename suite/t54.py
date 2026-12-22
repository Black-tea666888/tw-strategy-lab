# No flash of English for Chinese readers, and nothing jumps while a page opens on a slow phone.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8614'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
I="""window.__e=[];window.__s=0;new PerformanceObserver(l=>l.getEntries().forEach(e=>{if(!e.hadRecentInput)__s+=e.value})).observe({type:'layout-shift',buffered:true});
(function f(){const h=document.querySelector('.page h1, .hero h1'),n=document.querySelector('nav.main a, #tabbar span');[h,n].forEach(x=>{if(x&&x.textContent.trim()&&getComputedStyle(x).visibility==='visible'&&!/[\\u4e00-\\u9fff]/.test(x.textContent))__e.push(x.textContent.slice(0,30))});requestAnimationFrame(f)})()"""
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','zh-CN','en-US'):
   for h in ('home','markets','builder'):
    c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,service_workers='block'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); s=c.new_cdp_session(pg); s.send('Emulation.setCPUThrottlingRate',{'rate':4}); pg.add_init_script(I); pg.goto('http://localhost:8614/#/'+h); pg.wait_for_timeout(3000)
    e,v=pg.evaluate('[__e.length,__s]'); 
    if loc!='en-US': ok('%s %s shows no English first'%(loc,h),e==0,pg.evaluate('__e.slice(0,2)'))
    ok('%s %s steady'%(loc,h),v<.1,round(v,3)); ok('visible',pg.evaluate("getComputedStyle(document.querySelector('main')).visibility")=='visible'); c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
