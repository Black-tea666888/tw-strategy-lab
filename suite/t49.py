# Period analysis against an independent re-calculation, on random periods picked with the mouse.
import subprocess,time,re,json,random
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8603'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]; random.seed(11)
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
def sma(a,k): return [None if i<k-1 else sum(a[i-k+1:i+1])/k for i in range(len(a))]
def rsi(p,k=14):
    o=[50.0]*len(p); g=l=0.0
    for i in range(1,len(p)):
        d=p[i]-p[i-1]; u,w=max(d,0),max(-d,0)
        if i<=k: g+=u/k; l+=w/k
        else: g=(g*(k-1)+u)/k; l=(l*(k-1)+w)/k
        if i>=k: o[i]=100-100/(1+g/l) if l else 100.0
    return o
P2=lambda x:'%.2f'%(x*100)
nums=lambda s:[float(x) for x in re.findall(r'(-?[\d.]+)%',s)]
near=lambda a,b:abs(a-b*100)<0.0051
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(reduced_motion='reduce',locale='en-US',viewport={'width':1280,'height':1000}); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8603/#/analyze'); pg.wait_for_timeout(2000); kinds={'bull':0,'fall':0}; cases=0; few=0
  for sym in ['SIMIDX','SIM2001','SIM2003','SIM2005','SIM2009','SIM2012','SIM0056']:
    d=json.load(open(R+'/data/prices/%s.json'%sym)); C=d['close']; D=d['dates']; V=d['volume']; n=len(C); r=rsi(C); m60=sma(C,60); m20=sma(C,20); v20=sma(V,20)
    bbl=[None if i<19 else m20[i]-2*(sum((x-m20[i])**2 for x in C[i-19:i+1])/20)**.5 for i in range(n)]
    pg.evaluate("s=>{const e=document.getElementById('an-symbol');e.value=s;e.dispatchEvent(new Event('change'))}",sym); pg.wait_for_timeout(150)
    for rng in ('1y','3y','1y','3y'):
      bt=pg.locator('#an-range button'); 
      if bt.count(): bt.nth(bt.count()-1 if rng=='3y' else bt.count()-2).click()
      pg.click('#an-tool button[data-t=day]'); pg.wait_for_timeout(60); pg.evaluate("document.getElementById('an-chart').scrollIntoView({block:'center'})"); x=pg.locator('#an-chart').bounding_box(); a=x['x']+x['width']*random.uniform(.12,.75); w=x['width']*random.uniform(.02,.2)
      pg.mouse.move(a,x['y']+80); pg.mouse.down(); pg.mouse.move(a+w,x['y']+90,steps=3); pg.mouse.up(); pg.wait_for_timeout(120)
      t=pg.inner_text('#an-title'); ds=re.findall(r'\d{4}-\d\d-\d\d',t)
      if len(ds)<2: ok('selection',False,t); continue
      s,e=D.index(ds[0]),D.index(ds[1]); cases+=1; tag='%s %s..%s'%(sym,*ds)
      base=C[s-1] if s else C[s]; ret=C[e]/base-1; cards=pg.inner_text('#an-cards').replace('\n',' ')
      s0=max(0,s-1); mdd=0;dA=dB=s0;up=0;uA=uB=s0  # the first day counts, from the close before it
      for i in range(s0,e+1):
        for j in range(i,e+1):
          q=C[j]/C[i]-1
          if q<mdd-1e-15: mdd,dA,dB=q,i,j
          if q>up+1e-15: up,uA,uB=q,i,j
      if not(near(nums(cards)[0],ret) and '%.2f → %.2f'%(base,C[e]) in cards and near(nums(cards)[1],mdd)): ok('cards '+tag,False,(cards,ret,mdd))
      F=pg.inner_text('#an-find'); nOS=sum(r[i]<30 for i in range(s,e+1)); nOB=sum(r[i]>70 for i in range(s,e+1)); hi=lambda j:j>=60 and C[j]>max(C[j-60:j]); nHi=sum(hi(i) for i in range(s,e+1)); nBB=sum(bbl[i] is not None and C[i]<bbl[i] for i in range(s,e+1))
      if mdd<-.08 and 'dropped %s%% from the high on %s to the low on %s'%(P2(-mdd),D[dA],D[dB]) not in F: ok('fall text '+tag,False,(F,P2(mdd),D[dA],D[dB]))
      bull=ret>0 and not nOS and up>-mdd; kinds['bull' if bull else 'fall']+=1
      if bull and up>.08 and 'gained %s%% from the low on %s to the high on %s'%(P2(up),D[uA],D[uB]) not in F: ok('rise text '+tag,False,F)
      for k,q in ((nOB,'above 70 on %d days'),(nOS,'below 30 on %d days'),(nHi,'60-day high on %d days'),(nBB,'lower Bollinger band on %d days')):
        if bool(k)!=(q.split('%d')[0] in F) or (k and q%k not in F): ok('finding '+q+' '+tag,False,(k,F))
      # setup scan
      rm,rx=min(r[s:e+1]),max(r[s:e+1]); low=min(range(s,e+1),key=lambda i:C[i]); pv=V[max(0,s-20):s]; vr=(sum(V[s:e+1])/(e-s+1))/(sum(pv)/len(pv)) if pv and sum(pv) else None
      import math
      js=lambda v:math.floor(v+.5); vol=js(vr*10)/10 if vr and vr>1.3 else None
      if bull: g={'ob':70 if nOB else math.floor(rx-2) if rx>55 else None,'hi':nHi>0,'vol':vol}; 
      else: g={'rsi':30 if nOS else math.ceil(rm+2) if rm<40 else None,'bb':nBB>0,'b60':js((C[low]/m60[low]-1)*100)/100 if m60[low] and C[low]/m60[low]-1<-.05 else None,'vol':vol}
      if not any(g.values()): g={'rsi':40}
      H=[];last=-99
      for i in range(60,n):
        o=True
        if g.get('rsi'): o=o and r[i]<g['rsi']
        if g.get('bb'): o=o and C[i]<bbl[i]
        if g.get('b60'): o=o and C[i]/m60[i]-1<=g['b60']
        if g.get('ob'): o=o and r[i]>g['ob']
        if g.get('hi'): o=o and hi(i)
        if g.get('vol') : o=o and v20[i]/v20[i-20]>=g['vol']
        if o and i-last>=10: H.append(i); last=i
      O=[i for i in H if not s<=i<=e]; hc=pg.inner_text('#an-hist-cards').replace('\n',' '); note=pg.inner_text('#an-hist-note'); want=[]
      for k in (5,10,20):
        f=[C[i+k]/C[i]-1 for i in O if i+k<n]
        if f: want+=[sum(f)/len(f),sum(x>0 for x in f)/len(f)]
      got=nums(hc)
      if int(re.search(r'\d+',hc).group())!=len(O) or len(got)!=len(want) or not all(near(x,y) for x,y in zip(got,want)): ok('history '+tag,False,(g,len(O),hc,want))
      bw=[]
      for k in (5,10,20): f=[C[i+k]/C[i]-1 for i in range(60,n-k)]; bw+=[sum(f)/len(f),sum(x>0 for x in f)/len(f)]
      if not all(near(x,y) for x,y in zip(nums(note),bw)): ok('baseline '+tag,False,(note,bw))
      if (len(O)<10)!=('too few' in note): ok('caution '+tag,False,note)
      few+=len(O)<10
  ok('%d periods checked'%cases,cases>=25 and min(kinds.values())>4,(kinds,'few',few))
  pg.click('#an-strat'); pg.wait_for_timeout(1500); ok('turns into a rule',pg.evaluate('location.hash')=='#/builder' and len(pg.inner_text('#bd-money'))>30,pg.inner_text('#bd-plain'))
  b.close()
finally: srv.kill()
print('errs',errs)
