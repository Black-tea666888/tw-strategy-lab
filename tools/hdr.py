import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8668'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for L in ['en','zh-TW','de','ru','fr']:
   for W in [821,1024,1280,1440]:
    pg=b.new_page(viewport={'width':W,'height':700}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.add_init_script("localStorage.setItem('twlab-lang','%s')"%L)
    pg.goto('http://localhost:8668/#/home'); pg.wait_for_timeout(1000)
    r=pg.evaluate("(()=>{let mx=0,who='';document.querySelectorAll('header .right > *, header .right *').forEach(e=>{const r=e.getBoundingClientRect();if(r.width&&r.right>mx){mx=r.right;who=e.id||e.className}});const n=document.querySelector('nav.main').getBoundingClientRect();return [Math.round(mx),who,Math.round(n.right),document.documentElement.scrollWidth]})()")
    if r[0]>W or r[3]>W: print('OVER',L,W,r)
    pg.close()
  b.close()
finally: srv.kill()
print('done')
