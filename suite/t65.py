# 3D market: counts and values match the table, tapping a tower opens that stock, colors follow the setting, rests when unseen.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8626'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  def mk(loc,red=None):
      c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion=red); g=c.new_page(); g.add_init_script("window.__r=0;const f=requestAnimationFrame.bind(window);window.requestAnimationFrame=c=>{__r++;return f(c)}"); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8626/#/markets'); g.wait_for_timeout(1500); return g
  g=mk('zh-TW','reduce'); T=g.evaluate("[...document.querySelectorAll('#m-table tbody tr')].map(r=>[...r.cells].map(c=>c.innerText.trim()))"); T=[(re.search(r'SIM\w+',' '.join(r)).group(0),[x for x in r if '%' in x]) for r in T]
  g.click('#m-view [data-v=city]'); g.wait_for_timeout(500); num=lambda s:float(s.strip('%+'))
  for k,j in (('d1',0),('m1',1),('y1',2)):
      g.click(f'#m-heatk [data-k={k}]'); g.wait_for_timeout(300); tx=g.inner_text('#m-city .rl-say'); u,d=map(int,re.search(r'(\d+) 檔上漲，(\d+) 檔下跌',tx).groups()); ok(k+' counts',u==sum(num(r[1][j])>0 for r in T) and d==sum(num(r[1][j])<0 for r in T),tx.split('\n')[0])
      g.focus('#m-city canvas'); seen={}
      for q in range(len(T)): g.keyboard.press('ArrowRight'); g.wait_for_timeout(20); t=g.inner_text('#m-city .rl-say'); seen[re.search(r'SIM\w+',t).group(0)]=t.split()[0]
      ok(k+' values',len(seen)>=len(T)-1 and all(seen[a]==v[j] for a,v in T if a in seen),len(seen)); g.keyboard.press('Escape')
      g.evaluate("(()=>{const c=document.querySelector('#m-city canvas'),r=c.getBoundingClientRect();for(const t of ['pointerdown','pointerup'])c.dispatchEvent(new PointerEvent(t,{pointerId:1,bubbles:true,clientX:r.left+3,clientY:r.top+3}))})()"); ok(k+' tapping empty space clears',not g.is_visible('#m-city .rl-go'))
  g.locator('#m-city').scroll_into_view_if_needed(); r=g.locator('#m-city canvas').bounding_box(); g.touchscreen.tap(r['x']+r['width']*.5,r['y']+r['height']*.6); g.wait_for_timeout(300); s=re.search(r'SIM\w+',g.inner_text('#m-city .rl-say')); ok('a tap picks a tower',bool(s)); g.click('#m-city .rl-go'); g.wait_for_timeout(600); ok('and opens that stock',s.group(0) in g.inner_text('.page.on h1') or s.group(0) in g.inner_text('.page.on'),s.group(0))
  C="(()=>{const a=[...document.querySelectorAll('#m-heat a')].find(x=>x.innerText.includes('+'));return a.style.background})()"
  for loc,want in (('zh-TW','196, 48, 43'),('en-US','26, 127, 55')):
      g=mk(loc); g.click('#m-view [data-v=heat]'); g.wait_for_timeout(300); ok(loc+' heatmap gains color',want in g.evaluate(C),g.evaluate(C)); g.click('#m-view [data-v=city]'); g.wait_for_timeout(500); ok(loc+' no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=390)
      if loc=='en-US': ok('English only',not re.search('[\u4e00-\u9fff]',g.inner_text('#m-city')))
      g.click('#m-view [data-v=table]'); g.wait_for_timeout(1200); n=g.evaluate('__r'); g.wait_for_timeout(800); ok('rests when hidden',g.evaluate('__r')-n<5 and g.is_visible('#m-table'))
  b.close()
finally: srv.kill()
print('errs',errs)
