# Smooth sliders: many quick input events must end on exactly the same page as setting the value once; folded tables are built when opened.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8621'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
DRAG="""([i,to])=>new Promise(d=>{const e=document.getElementById(i),a=+e.value;let k=0;const f=()=>{k++;e.value=Math.round(a+(to-a)*k/20);e.dispatchEvent(new Event('input',{bubbles:true}));k<20?setTimeout(f,8):(e.dispatchEvent(new Event('change',{bubbles:true})),d())};f()})"""
ONCE="([i,to])=>{const e=document.getElementById(i);e.value=to;e.dispatchEvent(new Event('input',{bubbles:true}))}"
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for name,vp in (('phone',{'width':390,'height':844}),('computer',{'width':1280,'height':900})):
   def mk():
      c=b.new_context(locale='zh-TW',viewport=vp,reduced_motion='reduce'); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8621/#/home'); g.wait_for_timeout(1500); return g
   A,B=mk(),mk()
   for h,i,to in (('strategy','s-a',37),('strategy','s-stop',9),('portfolio','p-a',33),('portfolio','p-max',45),('signals','sg-a',11)):
      out=[]
      for g,js in ((A,DRAG),(B,ONCE)):
          g.evaluate("h=>location.hash='#/'+h",h); g.wait_for_timeout(500); g.evaluate(js,[i,to]); g.wait_for_timeout(500)
          g.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); g.wait_for_timeout(300); out.append(g.inner_text('.page.on'))
          rows=g.evaluate("[...document.querySelectorAll('.page.on table')].map(t=>t.rows.length)"); ok(f'{name} {i} tables filled',all(r>1 for r in rows),rows)
          g.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=innerWidth>980)")
      if out[0]!=out[1]: import difflib; print([x for x in difflib.unified_diff(out[0].split('\n'),out[1].split('\n'),n=0,lineterm='')][:8])
      ok(f'{name} {i} same after a drag',out[0]==out[1])
   g=A; g.evaluate("location.hash='#/robust'"); g.wait_for_timeout(900); r1=g.inner_text('#r-money'); g.evaluate("location.hash='#/home'"); g.wait_for_timeout(300); g.evaluate("location.hash='#/robust'"); g.wait_for_timeout(300); ok(name+' scenarios kept when coming back',r1 and g.inner_text('#r-money')==r1)
  b.close()
finally: srv.kill()
print('errs',errs)
