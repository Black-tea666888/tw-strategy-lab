# Market overview, stock page, monthly investing and the money sentences against an independent re-calculation.
import subprocess,time,re,json,math
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8605'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
S=[x['symbol'] for x in json.load(open(R+'/data/index.json'))['symbols']]; X={s:json.load(open(R+'/data/prices/%s.json'%s)) for s in S}
nums=lambda s:[float(x.replace(',','')) for x in re.findall(r'[-+]?\d[\d,]*\.?\d*',s)]
def vol(p): r=[p[i]/p[i-1]-1 for i in range(1,len(p))]; m=sum(r)/len(r); return math.sqrt(sum((x-m)**2 for x in r)/len(r)*252)
def mdd(p):
    k=p[0];o=0
    for v in p: k=max(k,v); o=min(o,v/k-1)
    return o
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(reduced_motion='reduce',locale='en-US',viewport={'width':1280,'height':1000}); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8605/#/markets'); pg.wait_for_timeout(2000)
  head=[x.strip() for x in pg.locator('#m-table thead th').all_inner_texts()]; print(head); bad=[]; got=0
  for r in pg.locator('#m-table tbody tr').all():
    T=r.locator('td').all_inner_texts(); s=next((x for x in S if any(x in t for t in T)),None)
    if not s: continue
    P=X[s]['close']; n=len(P); got+=1
    for h,t in zip(head,T):
      v=nums(t.replace('▲','').replace('▼',''))
      w={'1 day':P[-1]/P[-2]-1,'1 mo':P[-1]/P[-22]-1,'3 mo':P[-1]/P[-64]-1,'6 mo':P[-1]/P[-127]-1,'1 yr':P[-1]/P[-253]-1}.get(h)
      if w is not None and (not v or abs(v[0]-w*100)>.0051): bad.append((s,h,t,round(w*100,3)))
      if 'biggest drop' in h and abs(v[0]-mdd(P[-253:])*100)>.0051: bad.append((s,h,t,mdd(P[-253:])*100,mdd(P[-252:])*100))
      if 'olatil' in h and abs(v[0]-vol(P[-253:])*100)>.0051: bad.append((s,h,t,vol(P[-253:])*100,vol(P[-252:])*100))
  ok('market table, %d rows'%got,got==len(S) and not bad,bad[:4])
  for s in ('SIMIDX','SIM2009'):
    pg.goto('http://localhost:8605/?%s#/stock'%s); pg.wait_for_timeout(1500); P=X[s]['close'][-690:]
    pg.evaluate("s=>{const e=document.getElementById('st-symbol');e.value=s;e.dispatchEvent(new Event('change'))}",s); pg.locator('#st-range button').last.click(); pg.wait_for_timeout(300); T=pg.inner_text('#st-cards').replace('\n',' ')
    for w in (max(P),min(P),max(P[-252:]),min(P[-252:])): ok(s+' level %.2f'%w,'%.2f'%w in T)
    ok(s+' volatility and drop','%.2f%%'%(vol(P)*100) in T and '%.2f%%'%(mdd(P)*100) in T,(vol(P),mdd(P),T[-250:]))
  # monthly investing
  for s in ('SIM0050','SIM2001'):
    pg.goto('http://localhost:8605/?d%s#/dca'%s); pg.wait_for_timeout(1500); pg.evaluate("s=>{const e=document.getElementById('dca-symbol');e.value=s;e.dispatchEvent(new Event('change'))}",s); pg.wait_for_timeout(300)
    P=X[s]['close'];D=X[s]['dates'];n=len(P); yrs=float(pg.input_value('#dca-yrs')); amt=float(pg.input_value('#dca-amt')); st=max(0,n-round(yrs*252)); cash=inv=sh=0; last=None; mo=0
    for i in range(st,n):
      if D[i][:7]!=last:
        last=D[i][:7]; cash+=amt; inv+=amt; mo+=1; q=int(cash//P[i])
        while q and q*P[i]+max(1,math.floor(q*P[i]*.001425))>cash: q-=1
        if q: cash-=q*P[i]+max(1,math.floor(q*P[i]*.001425)); sh+=q
    fin=cash+sh*P[-1]; lump=inv
    q=inv/(1.001425); lump=q/P[st]*P[-1]; t=nums(pg.inner_text('#dca-money'))
    ok('monthly '+s,t[0]==amt and t[1]==mo and t[2]==inv and abs(t[3]-fin)<=1 and abs(t[4]-lump)<=3,(t,fin,lump))
  # sentences agree with the cards
  for h,m,k in (('strategy','#s-money','#s-cards'),('portfolio','#p-money','#p-cards')):
    pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(900); t=nums(pg.inner_text(m)); q=[float(x) for x in re.findall(r'(-?[\d.]+)%',pg.inner_text(k))]
    ok('sentence '+h,t[0]==100000 and abs(t[2]-1000*(100+q[0]))<=6 and abs(t[4]-1000*(100+q[1]))<=6 and t[3]<=t[2],(pg.inner_text(m),q[:2]))
  b.close()
finally: srv.kill()
print('errs',errs)
