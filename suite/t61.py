# Cards fill their rows on phone, tablet and computer; amounts never break over two lines; tickets sit beside results on a tablet.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8623'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
J="""()=>[...document.querySelectorAll('.page.on .cards')].filter(e=>e.offsetWidth&&e.children.length).map(e=>{const R=e.getBoundingClientRect(),c=[...e.children].map(x=>x.getBoundingClientRect()),rows={};c.forEach(r=>{const k=Math.round(r.top);rows[k]=Math.max(rows[k]||0,r.right)});
 return {id:e.id,gap:Math.max(...Object.values(rows).map(x=>R.right-x)),wrap:[...e.querySelectorAll('.v')].filter(v=>v.getBoundingClientRect().height>parseFloat(getComputedStyle(v).lineHeight)*1.5).map(v=>v.textContent)}})"""
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','en-US'):
   for w,h0 in ((390,844),(820,1180),(1280,900)):
    c=b.new_context(locale=loc,viewport={'width':w,'height':h0},reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto('http://localhost:8623/#/home'); pg.wait_for_timeout(1500)
    for h in ('builder','markets','stock','paper','signals','sizer','dca','strategy','portfolio','robust','challenge'):
      pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(700); pg.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); pg.wait_for_timeout(150)
      r=pg.evaluate(J); bad=[x for x in r if x['gap']>4 or x['wrap']]; ok(f'{loc} {w} {h}',not bad,bad or '')
    if w==820:
      for h in ('paper','sizer'):
        pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(400); ok(h+' side by side on a tablet',pg.evaluate("(()=>{const [a,b]=document.querySelector('.page.on .tradegrid').children;return a.getBoundingClientRect().right<b.getBoundingClientRect().left+1})()"))
    c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
