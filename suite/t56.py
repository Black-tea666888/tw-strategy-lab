# Ten years of imported prices work on every page, quickly.
import subprocess,time,random,datetime as dt
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8616'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
random.seed(9); L=['date,open,high,low,close,volume']; d=dt.date(2016,1,4); p=50.0
while len(L)<2501:
    if d.weekday()<5: o=p*(1+random.uniform(-.005,.005)); p*=1+random.gauss(.0004,.012); L.append('%s,%.2f,%.2f,%.2f,%.2f,%d'%(d,o,max(o,p)*1.003,min(o,p)*.997,p,random.randint(10**6,10**7)))
    d+=dt.timedelta(1)
open('/tmp/ten.csv','w').write('\n'.join(L)); errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8616/#/analyze'); pg.wait_for_timeout(1500); pg.evaluate("document.getElementById('an-imp').open=true"); pg.fill('#imp-name','十年'); pg.set_input_files('#imp-px','/tmp/ten.csv'); pg.click('#imp-go'); pg.wait_for_timeout(700); ok('imported','2500' in pg.inner_text('#imp-msg'),pg.inner_text('#imp-msg'))
  J="""([p,id])=>{location.hash='#/'+p;return new Promise(r=>setTimeout(()=>{const e=document.getElementById(id),o=[...e.options].find(x=>x.value.includes('MY:'));if(!o){r('no option');return}const t=performance.now();e.value=o.value;e.dispatchEvent(new Event('change',{bubbles:true}));setTimeout(()=>r(Math.round(performance.now()-t)),0)},400))}"""
  for h,i in (('builder','bd-symbol'),('check','k-symbol'),('strategy','s-symbol'),('compare','c-symbol'),('optimize','o-symbol'),('stock','st-symbol'),('dca','dca-symbol'),('paper','pt-symbol')):
    v=pg.evaluate(J,[h,i]); pg.wait_for_timeout(700); t=pg.inner_text('.page.on'); ok(h,isinstance(v,int) and v<1500 and 'NaN' not in t and 'undefined' not in t and 'Infinity' not in t,v)
  pg.evaluate("location.hash='#/builder'"); pg.wait_for_timeout(600); ok('about ten years','9.9 年' in pg.inner_text('#bd-money') and '不含股利' in pg.inner_text('#bd-money'),pg.inner_text('#bd-money'))
  for x in ('#bk-run','#bt-run'): t=time.time(); pg.click(x); pg.wait_for_timeout(300); print(x,round(time.time()-t,2))
  ok('checks done',pg.locator('#bk-tests .test').count()>=5); b.close()
finally: srv.kill()
print('errs',errs)
