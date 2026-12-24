# 3D relief: every point is a real backtest, turns by finger, page still scrolls, rests when unseen, works without WebGL; motion follows the reduced-motion setting.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8625'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
RAF="(()=>{window.__r=0;const f=window.requestAnimationFrame.bind(window);window.requestAnimationFrame=c=>{window.__r++;return f(c)}})()"
GL=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=GL)
  def mk(url,init='',**k):
      c=b.new_context(**{'locale':'zh-TW','viewport':{'width':390,'height':844},'is_mobile':True,'has_touch':True,**k}); g=c.new_page(); g.add_init_script(RAF+';'+init); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8625/#/'+url); g.wait_for_timeout(1500); return g
  ready="i=>{const e=document.querySelector(i+' .rl-say');return e&&e.innerText.length>5&&!document.querySelector(i).classList.contains('busy')}"
  g=mk('home'); g.wait_for_function(ready,arg='#h-relief',timeout=20000); say=lambda i='#h-relief':g.inner_text(i+' .rl-say')
  ok('home shows the relief',g.is_visible('#h-relief canvas') and not g.is_visible('#h-chart') and '400' in say(),say())
  g.evaluate("document.querySelector('#h-relief').scrollIntoView({behavior:'instant',block:'center'})"); g.wait_for_timeout(1800)
  r=g.locator('#h-relief canvas').bounding_box(); a0=g.locator('#h-relief canvas').screenshot()
  g.evaluate("""()=>{const c=document.querySelector('#h-relief canvas'),r=c.getBoundingClientRect(),e=(t,x)=>c.dispatchEvent(new PointerEvent(t,{pointerId:1,pointerType:'touch',bubbles:true,clientX:r.left+x,clientY:r.top+150}));e('pointerdown',60);for(let x=60;x<260;x+=20)e('pointermove',x);e('pointerup',260)}"""); g.wait_for_timeout(1200)
  ok('a swipe turns it and picks nothing',g.locator('#h-relief canvas').screenshot()!=a0 and not g.is_visible('#h-relief .rl-go')); ok('vertical swipes still scroll the page',g.evaluate("getComputedStyle(document.querySelector('#h-relief canvas')).touchAction")=='pan-y')
  for sym in ('SIM-06','SIM-07'):
      if sym!='SIM-06': g.click('#h-relief .rl-next'); g.wait_for_function("s=>document.querySelector('#h-relief .rl-say').innerText.includes(s)",arg=sym,timeout=20000) if 0 else g.wait_for_timeout(2500); ok('same setting kept for the next stock',keep in say(),say())
      r=g.locator('#h-relief canvas').bounding_box(); g.mouse.click(r['x']+r['width']*.5,r['y']+r['height']*.55); g.wait_for_timeout(300)
      t=say(); v,a_,b_=re.search(r'([+-]?[\d.]+)%',t).group(1),*re.search(r'短 (\d+) 天、長 (\d+) 天',t).groups(); keep='短 %s 天、長 %s 天'%(a_,b_); g.click('#h-relief .rl-go'); g.wait_for_timeout(1000)
      ok(sym+' opens that very backtest',g.evaluate("[document.getElementById('s-a').value,document.getElementById('s-b').value]")==[a_,b_] and sym in g.evaluate("document.getElementById('s-symbol').selectedOptions[0].textContent"),(a_,b_))
      ok(sym+' same result there',v.lstrip('+') in g.inner_text('#s-cards .card:first-child'),v)
      g.go_back(); g.wait_for_timeout(900); ok('back slides the other way',g.evaluate("document.querySelector('.page.on').classList.contains('back')")); g.evaluate("document.querySelector('#h-relief').scrollIntoView({behavior:'instant',block:'center'})"); g.wait_for_timeout(500)
  # rest when it cannot be seen
  g=mk('home'); g.wait_for_function(ready,arg='#h-relief',timeout=20000); g.evaluate("location.hash='#/learn'"); g.wait_for_timeout(1500); n=g.evaluate('__r'); g.wait_for_timeout(1000); ok('no drawing on other pages',g.evaluate('__r')-n<5,g.evaluate('__r')-n)
  # settings map: points agree with the table, keyboard works, metric switch
  g=mk('optimize'); g.wait_for_function(ready,arg='#o-relief',timeout=20000); g.evaluate("document.querySelector('#o-relief canvas').focus({preventScroll:true})"); g.keyboard.press('ArrowLeft'); g.wait_for_timeout(200)
  def go(a,b):
      for _ in range(60):
          x,y=map(int,re.search(r'短 (\d+) 天、長 (\d+) 天',say('#o-relief')).groups())
          if (x,y)==(a,b): return
          g.keyboard.press('ArrowDown' if x<a else 'ArrowUp' if x>a else 'ArrowRight' if y<b else 'ArrowLeft')
  for a_,b_ in ((10,60),(20,60),(40,120),(30,60)):
      go(a_,b_); t=say('#o-relief'); cell=g.inner_text(f'#o-grid td[data-a="{a_}"][data-b="{b_}"]'); ok(f'{a_}/{b_} equals the table',abs(float(re.search(r'([+-]?[\d.]+)%',t).group(1))-float(cell.strip('%')))<=.51,(t.split()[0],cell))
  g.select_option('#o-metric','sharpe'); g.wait_for_timeout(2500); go(20,60) if '短' in say('#o-relief') else None; ok('follows the chosen measure','%' not in g.inner_text('#o-relief .rl-flag'),g.inner_text('#o-relief .rl-flag'))
  # reduced motion: no swaying
  g=mk('home',reduced_motion='reduce'); g.wait_for_function(ready,arg='#h-relief',timeout=20000); g.evaluate("document.querySelector('#h-relief').scrollIntoView({behavior:'instant',block:'center'})"); g.wait_for_timeout(1500); n=g.evaluate('__r'); g.wait_for_timeout(1000); ok('still with reduced motion',g.evaluate('__r')-n<5,g.evaluate('__r')-n)
  # no WebGL: the old chart is there
  g=mk('home',"const q=HTMLCanvasElement.prototype.getContext;HTMLCanvasElement.prototype.getContext=function(k,...a){return /webgl/.test(k)?null:q.call(this,k,...a)}"); ok('falls back to the chart',g.is_visible('#h-chart') and not g.is_visible('#h-relief')); g.evaluate("location.hash='#/optimize'"); g.wait_for_timeout(700); ok('map page hides the 3D part',not g.is_visible('.o3d') and g.is_visible('#o-grid'))
  # dock pill sits on the current tab
  for h in ('home','markets','check'):
      g.evaluate("h=>location.hash='#/'+h",h); d=0
      for _ in range(30):
          d=g.evaluate("(()=>{const a=document.querySelector('#tabbar a.on'),k=document.getElementById('tab-ink');return k.style.transform==='translateX('+a.offsetLeft+'px)'&&k.offsetWidth===a.offsetWidth&&k.offsetLeft===0})()")
          if d: break
          g.wait_for_timeout(100)
      ok('dock light on '+h,d,g.evaluate("(()=>{const a=document.querySelector('#tabbar a.on')?.getBoundingClientRect(),e=document.getElementById('tab-ink');return [location.hash,a&&a.left,a&&a.width,e.getBoundingClientRect().left,e.style.cssText,e.offsetParent&&1]})()"))
  g=mk('home',locale='en-US'); g.wait_for_function(ready,arg='#h-relief',timeout=20000); ok('English only',not re.search('[\u4e00-\u9fff]',g.inner_text('#h-relief')),g.inner_text('#h-relief')); ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=390)
  b.close()
finally: srv.kill()
print('errs',errs)
