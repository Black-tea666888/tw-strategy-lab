# Portfolio page: turnover, costs, share invested and each symbol's volatility against an independent re-calculation in money and shares held.
import subprocess,time,re,math,os
from playwright.sync_api import sync_playwright
R=os.environ.get('SITE','/home/claude/tw-strategy-lab')
srv=subprocess.Popen(['python3','-m','http.server','8706'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
M=0xffffffff
def rng(a):
    def f():
        nonlocal a
        a=(a+0x6D2B79F5)&M; t=((a^a>>15)*(1|a))&M; t=((t+(((t^t>>7)*(61|t))&M))&M)^t
        return ((t^t>>14)&M)/4294967296
    return f
U=[(.0006,.012),(.0003,.018),(.0008,.022),(-.0002,.015),(.0004,.010),(.0010,.028),(.0002,.016),(.0005,.020)]
def path(i,seed=7,n=750):
    r=rng(seed*31+i+1); p=[100.]
    for _ in range(n-1): u=max(r(),1e-12); v=r(); p.append(p[-1]*math.exp(U[i][0]+U[i][1]*math.sqrt(-2*math.log(u))*math.cos(2*math.pi*v)))
    return p
P=[path(i) for i in range(8)]
def sma(p,a,b): return [0 if t<b-1 else int(sum(p[t-a+1:t+1])/a>sum(p[t-b+1:t+1])/b) for t in range(len(p))]
SG=[sma(p,20,60) for p in P]
def run(sel,every,cap,buy,sell):
    # money in each symbol plus cash, starting with 1
    k=len(sel); h=[0.]*k; cash=1.; was=[0]*k; turn=paid=inv=0.
    for t in range(1,750):
        on=[SG[i][t-1] for i in sel]; tot=cash+sum(h); full=t==1 or (every and (t-1)%every==0)
        if full or on!=was:
            each=min(cap,1/sum(on)) if any(on) else 0
            if full: w=[each*x for x in on]
            else:
                w=[h[j]/tot if on[j] else 0 for j in range(k)]; new=[j for j in range(k) if on[j] and w[j]<1e-9]; free=max(0,1-sum(w)); need=each*len(new)
                for j in new: w[j]=each*min(1,free/need)
            b=sum(max(0,w[j]*tot-h[j]) for j in range(k)); s=sum(max(0,h[j]-w[j]*tot) for j in range(k)); cost=b*buy+s*sell
            turn+=(b+s)/2/tot; paid+=cost; tot-=cost; h=[x*tot for x in w]; cash=tot-sum(h)
        was=on; h=[h[j]*P[sel[j]][t]/P[sel[j]][t-1] for j in range(k)]; inv+=sum(h)/(cash+sum(h))
    return cash+sum(h)-1,turn,paid,inv/749
num=lambda s:float(re.search(r'-?[\d.]+',s.replace(',','')).group())
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  def page(L,**k):
    c=b.new_context(reduced_motion='reduce',locale='en-US',**k); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.add_init_script("localStorage.setItem('twlab-lang','%s')"%L); pg.goto('http://localhost:8706/#/portfolio'); pg.wait_for_timeout(1500); return pg
  pg=page('en',viewport={'width':1280,'height':1000}); pg.evaluate("document.querySelectorAll('[data-page=portfolio] details').forEach(d=>d.open=true)")
  for sel,every,cap,cost in ((range(8),21,.25,1),(range(8),0,.25,1),([0,2,5],63,.5,1),([0,2,5],21,1,0)):
    pg.evaluate("""([sel,ev,cap,cost])=>{for(let i=0;i<8;i++)document.getElementById('p-sym-'+i).checked=sel.includes(i);const S=(i,v)=>{const e=document.getElementById(i);if(e.type=='checkbox')e.checked=v;else e.value=v;['input','change'].forEach(n=>e.dispatchEvent(new Event(n,{bubbles:true})))};S('p-rebal',ev);S('p-max',cap);S('p-costs',!!cost)}""",[list(sel),str(every),str(int(cap*100)),cost]); pg.wait_for_timeout(700)
    W=run(list(sel),every,cap,*((.001925,.004925) if cost else (0,0))); C=pg.locator('#p-cards .card'); T=C.nth(4).inner_text(); K=pg.locator('#p-kpi tbody tr').last.locator('td').all_inner_texts(); N=pg.inner_text('#p-turnover'); ns=[float(x) for x in re.findall(r'\d+\.\d+',N)]
    got=(num(C.nth(0).locator('.v').inner_text().replace('▲','').replace('▼','')),num(C.nth(4).locator('.v').inner_text()),num(K[1]))
    ok('return, turnover, invested',abs(got[0]-W[0]*100)<.006 and abs(got[1]-W[1])<.051 and abs(got[2]-W[3]*100)<.006 and 'invested' in K[0],(got,[round(x,4) for x in W],K))
    ok('costs shown only when charged',(abs(num(C.nth(4).locator('.s').inner_text())-W[2]*100)<.006 and abs(ns[1]-W[2]*100)<.006) if cost else C.nth(4).locator('.s').count()==0 and len(ns)==1,(T.replace('\n',' '),N))
  hd=[x.strip() for x in pg.locator('#p-assets thead th').all_inner_texts()]; j=next(i for i,x in enumerate(hd) if 'olatil' in x)
  for r in pg.locator('#p-assets tbody tr').all():
    T=r.locator('td').all_inner_texts(); q=P[int(T[0][-1])-1]; x=[q[i]/q[i-1]-1 for i in range(1,750)]; m=sum(x)/749; v=math.sqrt(sum((y-m)**2 for y in x)/748*252)*100
    ok('volatility of '+T[0],abs(num(T[j])-v)<.006,(T[j],round(v,2)))
  for L in ('zh-TW','zh-CN'):
    pg=page(L,viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg.evaluate("document.querySelectorAll('[data-page=portfolio] details').forEach(d=>d.open=true)"); pg.wait_for_timeout(500)
    t=pg.inner_text('#p-turnover')+pg.locator('#p-kpi tbody tr').last.inner_text()+pg.locator('#p-cards .card').nth(4).inner_text()
    ok(L+' has no English',not re.search('[A-Za-z]{3}',t),t); ok(L+' fits the phone',pg.evaluate('document.documentElement.scrollWidth')<=390); pg.screenshot(path='/tmp/t66_%s.png'%L,full_page=True)
  b.close()
finally: srv.kill()
print('errs',errs)
