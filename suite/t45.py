# Paper trading and futures challenge against an independent re-calculation; builder and check page flow.
import subprocess,time,json,math,random
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8696'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
import glob
def LAST(s):
    d=json.load(open([x for x in glob.glob(R+'/data/**/*.json',recursive=True) if s in x][0])); return (d.get('close') or d['c'])[-1]
near=lambda a,b:abs(a-b)<1e-6*max(1,abs(b))
def fee(sym,side,val): return max(20,math.floor(val*0.001425))+(math.floor(val*(0.001 if sym.startswith('SIM00') else 0.003)) if side=='sell' else 0)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':1280,'height':900}); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  data={}
  pg.on('response',lambda r: data.__setitem__(r.url.split('/')[-1],r) if '/data/' in r.url else None)
  pg.goto('http://localhost:8696/#/paper'); pg.wait_for_timeout(2500)
  # ---- paper trading
  cash=5000000.0; pos={}; real=0.0; random.seed(5); n=0
  px={}
  for k in range(14):
    syms=pg.evaluate("[...document.getElementById('pt-symbol').options].map(o=>o.value)"); held=[s for s in pos if pos[s][0]>0]
    side='sell' if held and random.random()<.45 else 'buy'; sym=random.choice(held if side=='sell' else syms); q=random.choice([1,37,500,1000,1500])
    if side=='sell': q=min(q,pos[sym][0])
    pg.select_option('#pt-symbol',sym) if pg.is_visible('#pt-symbol') else pg.evaluate("s=>{const e=document.getElementById('pt-symbol');e.value=s;e.dispatchEvent(new Event('change'))}",sym)
    pg.click('#pt-side button[data-v=%s]'%side); pg.fill('#pt-qty',str(q)); pg.click('#pt-submit'); pg.click('#pt-ok'); pg.wait_for_timeout(60)
    st=json.loads(pg.evaluate("localStorage.getItem('twlab-paper-v2')")); f=st['fills'][0]
    P=LAST(sym); px[sym]=P
    if not near(f['px'],P): ok('paper: fills at last close',False,(sym,f['px'],P))
    v=P*q; fe=fee(sym,side,v); h=pos.setdefault(sym,[0,0.0])
    if side=='buy': cash-=v+fe; h[0]+=q; h[1]+=v+fe
    else: avg=h[1]/h[0]; real+=v-fe-avg*q; cash+=v-fe; h[1]-=avg*q; h[0]-=q
    if not near(st['cash']['TWD'],cash) or f['qty']!=q or f['side']!=side or not near(f['fee'],fe): ok('paper step %d'%k,False,(st['cash']['TWD'],cash,f))
    n+=1
  st=json.loads(pg.evaluate("localStorage.getItem('twlab-paper-v2')"))
  ok('paper: %d orders, cash'%n,near(st['cash']['TWD'],cash),round(cash,2)); ok('paper: realised profit',near(sum(f['pnl'] or 0 for f in st['fills']),real),round(real,2))
  ok('paper: cost of holdings',all(near(st['pos'][s]['cost'],pos[s][1]) for s in st['pos']) and set(st['pos'])=={s for s in pos if pos[s][0]})
  eq=cash+sum(px[s]*pos[s][0] for s in pos); ok('paper: equity card',('%d'%round(eq)) in pg.inner_text('#pt-cards').replace(',',''),round(eq,2))
  ok('paper: close button reads 平倉',not st['pos'] or pg.locator('#pt-pos button[data-close]').first.inner_text()=='平倉')
  # refuse what is not affordable or not held
  pg.click('#pt-side button[data-v=buy]'); pg.fill('#pt-qty','99999999'); pg.click('#pt-submit'); pg.click('#pt-ok'); ok('paper: refuses too large an order',near(json.loads(pg.evaluate("localStorage.getItem('twlab-paper-v2')"))['cash']['TWD'],cash) and len(pg.inner_text('#pt-msg'))>2)
  # ---- futures challenge
  M={'TX':(200,60,1),'MTX':(50,30,.25),'TMF':(10,15,.05)}; seen=set(); steps=0
  for run in range(14):
    pg.evaluate("localStorage.removeItem('twlab-challenge-v2')"); pg.goto('http://localhost:8696/?r=%d#/challenge'%run); pg.wait_for_timeout(1300)
    pg.click('#ch-start') if pg.locator('#ch-start').count() else pg.locator('#ch-setup button.primary').click()
    S=lambda: json.loads(pg.evaluate("localStorage.getItem('twlab-challenge-v2')"))
    s=S(); bal=peak=day=1000000.0; P={}; log=[]; traded=False; status='active'
    close=lambda sym:float(pg.inner_text('#ch-spec').split('NT$')[0].split('最新')[-1].strip(' ·').replace(',','')) if 0 else None
    cl=pg.evaluate("fetch('data/index.json').then(r=>r.json())") if run==0 else cl
    if run==0:
      import glob,os
      F=[x for x in glob.glob(R+'/data/**/*.json',recursive=True) if 'SIMIDX' in x]
      if F: d=json.load(open(F[0])); C=d.get('close') or d.get('c')
      else:
        d=cl.get('data',{}).get('SIMIDX') or next(x for x in cl.get('list',[]) if x.get('symbol')=='SIMIDX'); C=d['close']
    def fill(sym,q,i):
      global bal,traded
      m,fe,_=M[sym]; x=C[i]+(1 if q>0 else -1); h=P.setdefault(sym,[0,0.0]); r=0
      if h[0]*q>=0: h[1]=(h[1]*h[0]+x*q)/(h[0]+q); h[0]+=q
      else:
        k=min(abs(q),abs(h[0]))*(1 if h[0]>0 else -1); r=(x-h[1])*k*m; h[0]-=k; rest=q+k
        if rest: h[0]=rest; h[1]=x
      bal+=r-abs(q)*fe; traded=True
      if h[0]==0: del P[sym]
    E=lambda i: bal+sum((C[i]-h[1])*h[0]*M[y][0] for y,h in P.items())
    i=s['idx']
    for step in range(28):
      if random.random()<.55:
        sym=random.choice(list(M)); side=random.choice([1,-1]); q=random.choice([1,2,3])
        cur=P.get(sym,[0])[0]; used=sum(abs(h[0])*M[y][2] for y,h in P.items() if y!=sym)+abs(cur+side*q)*M[sym][2]
        pg.evaluate("s=>{const e=document.getElementById('ch-sym');e.value=s;e.dispatchEvent(new Event('change'))}",sym); pg.fill('#ch-qty',str(q)); pg.click('#ch-buy' if side>0 else '#ch-sell')
        if used<=4+1e-9: fill(sym,side*q,i)
      pg.click('#ch-next'); i+=1; steps+=1; tr=traded; traded=False
      e=E(i); pnl=e-day; ev=''
      if pnl<=-20000 and P:
        for y in list(P): fill(y,-P[y][0],i)
        traded=False; e=E(i); pnl=e-day; ev='dll'
      peak=max(peak,e); log.append((pnl,tr)); thr=min(1000000,peak-40000)
      if e<=thr:
        for y in list(P): fill(y,-P[y][0],i)
        status='failed'
      else:
        tot=e-1000000; best=max([0]+[x for x,_ in log])
        if tot>=60000 and best/tot<=.5 and sum(t for _,t in log)>=2: status='passed'
      day=E(i); seen.add(ev or status); s=S()
      if not(near(s['bal'],bal) and near(s['peak'],peak) and s['status']==status and s['idx']==i and near(s['log'][0]['pnl'],pnl) and s['log'][0]['traded']==tr): ok('challenge run %d step %d'%(run,step),False,(s['bal'],bal,s['peak'],peak,s['status'],status,s['log'][0],pnl,tr)); break
      if status!='active': break
  ok('challenge: %d sessions match'%steps,steps>40,sorted(seen))
  c.close()
  # ---- builder and check on a phone
  c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8696/#/builder'); pg.wait_for_timeout(2500)
  ok('phone: rule editor starts closed',not pg.is_visible('#bd-run')); print('page height',pg.evaluate('document.documentElement.scrollHeight'),'cards at',pg.evaluate("document.getElementById('bd-cards').getBoundingClientRect().top+scrollY|0"))
  pg.locator('#bd-rules>summary').tap(); ok('opens on tap',pg.is_visible('#bd-run')); pg.reload(); pg.wait_for_timeout(2000); ok('choice remembered',pg.is_visible('#bd-run'))
  pg.goto('http://localhost:8696/#/check'); pg.wait_for_timeout(1500); a=pg.inner_text('#k-meta'); ok('check: score on arrival','SIMIDX' in a,a)
  pg.evaluate("const e=document.getElementById('k-a');e.value=10;e.dispatchEvent(new Event('input',{bubbles:true}))"); pg.wait_for_timeout(700); ok('check: follows the slider','10/20' in pg.inner_text('#k-meta'))
  pg.screenshot(path='/tmp/c45.png',full_page=True); pg.goto('http://localhost:8696/?z#/builder'); pg.evaluate("localStorage.removeItem('twlab-open-bd-rules')"); pg.reload(); pg.wait_for_timeout(3500); pg.screenshot(path='/tmp/b45.png',full_page=True)
  b.close()
finally: srv.kill()
print('errs',errs)
