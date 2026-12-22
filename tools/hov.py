# contrast of every hovered button in dark mode
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8610'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
JS="""e=>{const P=c=>{const m=c.match(/[\\d.]+/g).map(Number);return m};const L=c=>{const f=c.slice(0,3).map(v=>{v/=255;return v<=.03928?v/12.92:((v+.055)/1.055)**2.4});return .2126*f[0]+.7152*f[1]+.0722*f[2]};let n=e,bg=null;while(n){const s=getComputedStyle(n);if(s.backgroundImage!=='none'&&n===e)return 99;const c=P(s.backgroundColor);if(c.length<4||c[3]>.6){bg=c;break}n=n.parentElement}bg=bg||[5,11,24];const a=L(P(getComputedStyle(e).color)),b=L(bg);return (Math.max(a,b)+.05)/(Math.min(a,b)+.05)}"""
bad=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for th in ('dark','light'):
   pg=b.new_page(viewport={'width':1280,'height':2500}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.add_init_script("localStorage.setItem('twlab-theme','%s');localStorage.setItem('twlab-lang','zh-TW')"%th); pg.goto('http://localhost:8610/#/home'); pg.wait_for_timeout(1500)
   for h in ['home','builder','check','markets','paper','dca','learn','stock','analyze','signals','alerts','sizer','challenge','strategy','portfolio','robust']:
    pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(500); seen=set()
    for e in pg.locator('.page.on button:visible, .page.on a.ghost:visible').all():
     k=e.get_attribute('class') or ''
     if k in seen or len(seen)>14 or e.is_disabled(): continue
     seen.add(k)
     try: e.hover(timeout=800); pg.wait_for_timeout(200); r=e.evaluate(JS)
     except Exception: continue
     if r<4 and (e.inner_text().strip()): bad.append((th,h,k,e.inner_text()[:20],round(r,1)))
  b.close()
finally: srv.kill()
print(bad)
