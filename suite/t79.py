# Futures challenge: starts on a sensible contract and says what one day can cost, re-calculated here; imported flows keep their own unit.
import subprocess,time,re,json
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8639'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
C=json.load(open(R+'/data/prices/SIMIDX.json'))['close']
def move(i):
    m=sorted(abs(C[k]-C[k-1]) for k in range(i-59,i+1)); return (m[29]+m[30])/2,m[59]
nums=lambda t:[int(x.replace(',','')) for x in re.findall(r'NT\$([\d,]+)',t)]
near=lambda a,b:len(a)==len(b) and all(abs(x-y)<=1 for x,y in zip(a,b))
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','en-US','zh-CN'):
   c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8639/#/challenge'); g.wait_for_timeout(1500); g.tap('#ch-start'); g.wait_for_timeout(500)
   S=lambda:json.loads(g.evaluate("localStorage.getItem('twlab-challenge-v2')")); i=S()['idx']; mid,top=move(i); K=lambda q:g.fill('#ch-qty',str(q)); T=lambda:g.inner_text('#ch-risk'); W=lambda:g.inner_text('#ch-risk .risk-w') if g.locator('#ch-risk .risk-w').count() else ''
   ok(loc+' starts on the mini contract',g.input_value('#ch-sym')=='MTX')
   t=T(); ok('mini, one contract',near(nums(t),[round(mid*50),round(top*50)]),t)
   if loc=='en-US': ok('no Chinese',not re.search('[\u4e00-\u9fff]',t))
   else: ok('translated',not re.search('usual|order',t))
   w={}
   for sym,m in (('TMF',10),('MTX',50),('TX',200)):
     g.evaluate("s=>{const e=document.getElementById('ch-sym');e.value=s;e.dispatchEvent(new Event('change',{bubbles:true}))}",sym)
     for q in (1,3,16):
       K(q); big=top*m*q; want=2 if big>=40000 else 1 if big>=20000 else 0; t=W(); w.setdefault(want,set()).add(t); ok(f'{sym} x{q}',near(nums(T()),[round(mid*m*q),round(big)]) and bool(t)==bool(want))
   ok('two different warnings, silence when safe',w.get(0)=={''} and all(len(x)==1 for x in w.values()) and len(set.union(*w.values()))==len(w),w)
   # holding: long 2 mini and short 3 micro is 70 per point
   sel=lambda s:g.evaluate("s=>{const e=document.getElementById('ch-sym');e.value=s;e.dispatchEvent(new Event('change',{bubbles:true}))}",s)
   sel('MTX'); K(2); g.click('#ch-buy'); sel('TMF'); K(3); g.click('#ch-sell'); K(1); t=T(); ok('what is held now, netted',near(nums(t)[2:4],[round(mid*70),round(top*70)]),t)
   ok('fits the phone',g.evaluate('document.documentElement.scrollWidth<=innerWidth')); g.screenshot(path='/tmp/c79_%s.png'%loc,full_page=True)
   g.click('#ch-flat'); sel('TX'); K(1); g.click('#ch-sell'); g.reload(); g.wait_for_timeout(1500); ok('after a reload the held contract is shown',g.input_value('#ch-sym')=='TX')
   c.close()
  # imported flows in their own unit
  import datetime,math
  D=[]; d=datetime.date(2026,1,5)
  while len(D)<90:
    if d.weekday()<5: D.append(d)
    d+=datetime.timedelta(1)
  for scale,unit in ((1,'units of your file'),(1e9,'100 million')):
   c=b.new_context(locale='en-US',viewport={'width':1280,'height':900}); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8639/#/analyze'); g.wait_for_timeout(1500)
   px='date,open,high,low,close,volume\n'+'\n'.join('%s,%.2f,%.2f,%.2f,%.2f,1000'%(x,100+k,101+k,99+k,100+5*math.sin(k/4)) for k,x in enumerate(D)); fl='date,foreign,trust,dealer\n'+'\n'.join('%s,%d,%d,%d'%(x,(k%5-2)*300*scale+scale*50,20*scale,-5*scale) for k,x in enumerate(D))
   g.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)")
   g.set_input_files('#imp-px',[{'name':'p.csv','mimeType':'text/csv','buffer':px.encode()}]); g.set_input_files('#imp-fl',[{'name':'f.csv','mimeType':'text/csv','buffer':fl.encode()}]); g.click('#imp-go'); g.wait_for_timeout(900)
   q=g.locator('#an-chart').bounding_box()
   if not g.is_visible('#an-flows-note'):
     g.mouse.move(q['x']+q['width']*.3,q['y']+40); g.mouse.down(); 
     for x,y in ((.6,40),(.6,200),(.3,200),(.3,45)): g.mouse.move(q['x']+q['width']*x,q['y']+y,steps=6)
     g.mouse.up(); g.wait_for_timeout(600)
   t=g.inner_text('#an-flows-note'); ok('flows note: '+unit,unit in t,t); c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
