# Phones: settings fold into one line that tells the truth, dock and AI step aside while reading and come back, with instructions.
import os; os.environ['TSL_FOLDED']='1'
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8638'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
P=['dca','check','strategy','portfolio','optimize','compare','robust','signals']
SUM="p=>document.querySelector('#set-'+p+' b').textContent.replace(/[\\u00a0\\u2060]+/g,' ')"
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w,h0 in (('zh-TW',390,844),('en-US',360,740),('zh-CN',820,1100)):
   c=b.new_context(locale=loc,viewport={'width':w,'height':h0},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8638/#/home'); g.wait_for_timeout(1200)
   go=lambda h,ms=1100:(g.evaluate("h=>location.hash='#/'+h",h),g.wait_for_timeout(ms))
   def scroll(d,n=6):
      for _ in range(n): g.evaluate("d=>scrollBy({top:d,behavior:'instant'})",d/n); g.wait_for_timeout(35)
      g.wait_for_timeout(420)
   tucked=lambda:g.evaluate("document.body.classList.contains('tuck')")
   bad=[]
   for h in P:
      go(h); r=g.evaluate("h=>{const s=document.querySelector('#setbox-'+h),b=document.querySelector('#set-'+h),q=b.getBoundingClientRect();return [getComputedStyle(s).display,b.getAttribute('aria-expanded'),b.innerText,q.right<=innerWidth&&q.height>=44&&q.height<110,document.documentElement.scrollWidth<=innerWidth]}",h)
      if r[0]!='none' or r[1]!='false' or len(r[2])<8 or not r[3] or not r[4] or (loc=='en-US' and re.search('[\u4e00-\u9fff]',r[2])) or (loc!='en-US' and re.search('Tap|SMA|Last',r[2])): bad.append((h,r))
   ok(f'{loc} {w}: eight pages folded with a readable line',not bad,bad or '')
   go('strategy'); g.tap('#set-strategy'); g.wait_for_timeout(200); ok('opens',g.is_visible('#s-symbol') or g.is_visible('#setbox-strategy .csel-btn'))
   g.evaluate("(()=>{const r=document.getElementById('s-a');r.value=33;r.dispatchEvent(new Event('input',{bubbles:true}));r.dispatchEvent(new Event('change',{bubbles:true}));const s=document.getElementById('s-symbol');s.selectedIndex=2;s.dispatchEvent(new Event('change',{bubbles:true}))})()"); g.wait_for_timeout(500)
   t=g.evaluate(SUM,'strategy'); ok('line follows the settings','33 / 60' in t and g.evaluate("document.getElementById('s-symbol').selectedOptions[0].textContent.trim()") in t,t)
   g.locator('#setbox-strategy .setdone').tap(); g.wait_for_timeout(900); ok('done folds it and shows the result',not g.is_visible('#setbox-strategy') and g.evaluate("(()=>{const m=document.getElementById('s-money').getBoundingClientRect();return m.top>40&&m.bottom<innerHeight})()"))
   g.evaluate("(()=>{const s=document.getElementById('s-strategy');s.value='momentum';s.dispatchEvent(new Event('change',{bubbles:true}))})()"); g.wait_for_timeout(400); t=g.evaluate(SUM,'strategy'); ok('one-number rule shows one number',' / ' not in t,t)
   # a page with a run button runs on closing
   go('check',1800); g.tap('#set-check'); m0=g.inner_text('#k-meta'); g.evaluate("(()=>{const r=document.getElementById('k-b');r.value=100;['input','change'].forEach(n=>r.dispatchEvent(new Event(n,{bubbles:true})))})()"); g.wait_for_timeout(200); g.locator('#setbox-check .setdone').tap(); g.wait_for_timeout(1500); ok('closing runs the check with the new numbers',g.inner_text('#k-meta')!=m0 and '/100' in g.inner_text('#k-meta'),g.inner_text('#k-meta'))
   go('robust',1500); g.tap('#set-robust'); g.evaluate("(()=>{const r=document.getElementById('r-n');r.value='25';r.dispatchEvent(new Event('change',{bubbles:true}))})()"); g.locator('#setbox-robust .setdone').tap(); g.wait_for_timeout(1300); ok('closing runs the scenarios',g.evaluate("document.getElementById('r-hist')._h.bins.reduce((a,b)=>a+b,0)")==25)
   # dock
   go('strategy'); ok('dock there on arrival',not tucked()); scroll(300); hint=g.evaluate("(()=>{const x=document.getElementById('dock-hint');return getComputedStyle(x).display!=='none'?x.textContent:''})()"); q=g.locator('#dock-tab').bounding_box(); ok('reading down tucks dock and AI, tab and instructions appear',tucked() and len(hint)>10 and q['y']+q['height']<=h0 and g.evaluate("document.getElementById('tabbar').contains(document.getElementById('ai-fab'))&&getComputedStyle(document.getElementById('tabbar')).opacity")=='0' and g.evaluate("getComputedStyle(document.getElementById('dock-tab')).visibility")=='visible',hint)
   g.tap('#dock-tab'); g.wait_for_timeout(450); ok('tab brings it back',not tucked() and g.evaluate("getComputedStyle(document.getElementById('tabbar')).opacity")=='1'); scroll(200); ok('instructions stop once learnt',tucked() and g.evaluate("getComputedStyle(document.getElementById('dock-hint')).display")=='none')
   scroll(-70); ok('reading up brings it back',not tucked()); scroll(260); g.evaluate("scrollTo({top:1e6,behavior:'instant'})"); g.wait_for_timeout(300); ok('end of page shows it',not tucked()); scroll(-900); scroll(300); go('markets'); ok('a new page starts with the dock',not tucked()); g.tap('#tabbar [data-tab=home]'); g.wait_for_timeout(500); ok('dock works','home' in g.evaluate('location.hash'))
   # remembered
   go('dca'); g.tap('#set-dca'); g.reload(); g.wait_for_timeout(1500); ok('open panel is remembered',g.is_visible('#setbox-dca') and g.inner_text('#set-dca b')!=''); g.tap('#set-dca'); g.reload(); g.wait_for_timeout(1300); ok('closed again too',not g.is_visible('#setbox-dca'))
   go('challenge'); y=g.locator('#ch-start').bounding_box(); ok('challenge: start on the first screen, rules one tap away',y['y']+y['height']<h0-80 and not g.is_visible('#ch-rules'),g.inner_text('#ch-say')); g.tap('#ch-more summary'); ok('rules open',g.is_visible('#ch-rules')); c.close()
  g=b.new_page(locale='zh-TW',viewport={'width':1280,'height':850}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.goto('http://localhost:8638/#/strategy'); g.wait_for_timeout(1300); g.evaluate("scrollBy(0,600)"); g.wait_for_timeout(300); ok('desktop unchanged',g.is_visible('#setbox-strategy') and not g.is_visible('#set-strategy') and not g.is_visible('#dock-tab') and not g.is_visible('#setbox-strategy .setdone') and not g.evaluate("document.body.classList.contains('tuck')"))
  b.close()
finally: srv.kill()
print('errs',errs)
