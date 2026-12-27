# The same number on every page: stock range = market overview, learn = market overview, buy & hold = strategy check; period analysis counts its first day.
import subprocess,time,re,json,math
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8677'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x if not v else '')
    if not v: errs.append(n)
S=[x['symbol'] for x in json.load(open(R+'/data/index.json'))['symbols']]; X={s:json.load(open(R+'/data/prices/%s.json'%s)) for s in S}
P2=lambda x:'%.2f%%'%(x*100); near=lambda a,b:abs(a-b*100)<.0051
pcts=lambda s:[float(x) for x in re.findall(r'([-+]?[\d.]+)%',s)]
def vol(p): r=[p[i]/p[i-1]-1 for i in range(1,len(p))]; m=sum(r)/len(r); return math.sqrt(sum((x-m)**2 for x in r)/len(r)*252)
def mdd(p):
    k=p[0];o=0
    for v in p: k=max(k,v); o=min(o,v/k-1)
    return o
PICK="([s,k])=>{const e=document.getElementById(s);e.value=k;e.dispatchEvent(new Event('change'))}"
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(reduced_motion='reduce',locale='en-US',viewport={'width':390,'height':844},has_touch=True,is_mobile=True); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  # stock page: every range is the change since that many trading days ago
  pg.goto('http://localhost:8677/#/stock'); pg.wait_for_timeout(2000); bad=[]
  for s in S:
    C=X[s]['close']; pg.evaluate(PICK,['st-symbol',s])
    for r,k in ((21,21),(63,63),(126,126),(252,252),(749,len(C)-1)):
      pg.evaluate("r=>document.querySelector('#st-range [data-r=\"'+r+'\"]').click()",r); q=pcts(pg.inner_text('#st-chg')); w=C[-1]/C[-1-k]-1
      if not near(q[1],w): bad.append((s,r,q,w))
      T=pg.text_content('#st-cards')
      if P2(vol(C[-1-k:])) not in T or P2(mdd(C[-1-k:])) not in T: bad.append((s,r,'cards',T))
  ok('stock ranges',not bad,bad[:3])
  # 3 years: no average before it has enough days
  pg.evaluate("()=>{for(const i of ['st-ma20','st-ma60']){const e=document.getElementById(i);if(!e.checked)e.click()}}"); pg.wait_for_timeout(200)
  x=pg.evaluate("()=>{const cv=document.getElementById('st-chart'),st=cv._getState();return [st.series.map(s=>s.from||0),st.tip(5),st.tip(30),st.tip(80)]}")
  ok('averages start when they exist',sorted(x[0])==[0,19,59] and 'SMA' not in x[1] and 'SMA 20' in x[2] and 'SMA 60' not in x[2] and 'SMA 60' in x[3],x)
  # learn shows the numbers of the market page
  pg.evaluate("location.hash='#/learn'"); pg.wait_for_timeout(900); L=pg.evaluate("document.querySelector('[data-page=learn]').textContent"); A,B=X['SIM0050']['close'][-253:],X['SIM2009']['close'][-253:]
  ok('learn = market overview',all(P2(v) in L for v in (vol(A),mdd(A),vol(B),mdd(B))),[P2(v) for v in (vol(A),mdd(A),vol(B),mdd(B))])
  # compare: buy & hold per year
  pg.evaluate("location.hash='#/compare'"); pg.wait_for_timeout(900); bad=[]
  for s in ('SIM2005','SIM2009','SIM0050'):
    pg.evaluate(PICK,['c-symbol',pg.evaluate("s=>[...document.querySelectorAll('#c-symbol option')].map(o=>o.value).find(v=>v.includes(s))",s)]); pg.wait_for_timeout(250); C=X[s]['close']; r=[C[i]/C[i-1]-1 for i in range(1,len(C))]; m=sum(r)/len(r); sh=m/math.sqrt(sum((v-m)**2 for v in r)/(len(r)-1))*math.sqrt(252)
    T=pg.evaluate("[...document.querySelectorAll('#c-table tbody tr')].map(r=>[...r.cells].map(c=>c.textContent)).find(r=>r.some(x=>x.includes('hold')))")
    if P2((C[-1]/C[0])**(252/(len(C)-1))-1) not in T or '%.2f'%sh not in T: bad.append((s,T,(C[-1]/C[0])**(252/(len(C)-1))-1,sh))
  ok('buy & hold a year',not bad,bad)
  # period analysis, one candle and short periods: the first day counts, from the close before it
  d=b.new_context(reduced_motion='reduce',locale='en-US',viewport={'width':1280,'height':1000}).new_page(); d.route('**/gstatic.com/**',lambda r:r.abort()); d.on('pageerror',lambda e:errs.append(str(e)))
  d.goto('http://localhost:8677/#/analyze'); d.wait_for_timeout(2000); s='SIM2009'; C=X[s]['close']; D=X[s]['dates']; d.evaluate(PICK,['an-symbol',s]); d.click('#an-range button[data-r="126"]'); d.click('#an-tool button[data-t=day]'); d.evaluate("document.getElementById('an-chart').scrollIntoView({block:'center'})"); d.wait_for_timeout(200); x=d.locator('#an-chart').bounding_box(); falls=one=0; bad=[]
  for k in range(24):
    a=x['x']+x['width']*(.08+.032*k); w=0 if k%3 else 40
    d.mouse.move(a,x['y']+80); d.mouse.down()
    if w: d.mouse.move(a+w,x['y']+80,steps=3)
    d.mouse.up(); d.wait_for_timeout(100); ds=re.findall(r'\d{4}-\d\d-\d\d',d.inner_text('#an-title')); i,j=D.index(ds[0]),D.index(ds[1]); Q=C[i-1:j+1]; T=d.inner_text('#an-cards').replace('\n',' '); dn=sum(Q[z]<Q[z-1] for z in range(1,len(Q)))
    one+=i==j; falls+=i==j and dn; q=pcts(T)
    if '%d / %d'%(dn,j-i+1) not in T or not near(q[0],Q[-1]/Q[0]-1) or not near(q[1],mdd(Q)): bad.append((ds,T,dn,mdd(Q)))
  ok('first day counts',not bad and one>5 and falls>1,(bad[:2],one,falls))
  # figures count up from zero and never dip below it, even when the first frame carries an earlier time
  e=b.new_context(locale='en-US',viewport={'width':1280,'height':900}).new_page(); e.route('**/gstatic.com/**',lambda r:r.abort()); e.on('pageerror',lambda x:errs.append(str(x)))
  e.add_init_script("window.__neg=[];window.__n=0;const q=requestAnimationFrame.bind(window);window.requestAnimationFrame=f=>q(t=>{f(t-60);const v=document.querySelector('#st-sigs .sv');if(v){window.__n++;if(v.textContent[0]==='-')window.__neg.push(v.textContent)}})")
  e.goto('http://localhost:8677/#/stock'); e.wait_for_timeout(2500); x=e.evaluate('[__n,__neg.slice(0,3)]'); ok('no figure below zero while counting',x[0]>5 and not x[1],x)
  b.close()
finally: srv.kill()
print('errs',errs)
