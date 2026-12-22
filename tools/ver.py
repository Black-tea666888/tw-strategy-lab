# independent implementation, written from the documented rules only (numpy, different structure)
import json,numpy as np
C,T,SL=.001425,.003,.0005
def sma(p,n): return np.array([p[max(0,i-n+1):i+1].mean() for i in range(len(p))])
def ema(p,n):
    o=[p[0]]
    for v in p[1:]: o.append(o[-1]+2/(n+1)*(v-o[-1]))
    return np.array(o)
def rsi(p,n):
    d=np.diff(p);u=np.clip(d,0,None);w=np.clip(-d,0,None);o=np.full(len(p),50.);g,l=u[:n].mean(),w[:n].mean();o[n]=100-100/(1+g/l) if l else 100
    for i in range(n,len(d)): g=(g*(n-1)+u[i])/n;l=(l*(n-1)+w[i])/n;o[i+1]=100-100/(1+g/l) if l else 100
    return o
def kd(d,n):
    c,h,lo=map(np.array,(d['close'],d['high'],d['low']));K=D=50.;ks,ds=[],[]
    for i in range(len(c)):
        a=max(0,i-n+1);H,L=h[a:i+1].max(),lo[a:i+1].min();r=100*(c[i]-L)/(H-L) if H>L else 50;K+=(r-K)/3;D+=(K-D)/3;ks.append(K);ds.append(D)
    return np.array(ks),np.array(ds)
def ser(s,d):
    p=np.array(d['close'],float);k,n=s;n=int(n) if k!='value' else n
    if k=='close':return p
    if k=='value':return np.full(len(p),float(n))
    if k=='sma':return sma(p,n)
    if k=='ema':return ema(p,n)
    if k=='rsi':return rsi(p,n)
    if k in'kd':return kd(d,n)[0 if k=='k' else 1]
    if k in('macd','macds'):
        m=ema(p,12)-ema(p,26);return m if k=='macd' else ema(m,9)
    if k in('bbu','bbl'):
        sd=np.array([p[max(0,i-n+1):i+1].std() for i in range(len(p))]);return sma(p,n)+(2 if k=='bbu' else -2)*sd
    if k=='hi':return np.array([np.nan if i==0 else p[max(0,i-n):i].max() for i in range(len(p))])
    if k=='lo':return np.array([np.nan if i==0 else p[max(0,i-n):i].min() for i in range(len(p))])
    if k=='vratio':v=np.array(d['volume'],float);return v/sma(v,n)
def cond(c,d):
    a,b=ser(c['l'],d),ser(c['r'],d);gt,lt=a>b,a<b;pa=np.r_[False,a[:-1]<=b[:-1]];pb=np.r_[False,a[:-1]>=b[:-1]]
    return {'gt':gt,'lt':lt,'xa':gt&pa,'xb':lt&pb}[c['op']]
bad=0;mx=0
for o in json.load(open('/tmp/js_out.json')):
    d=json.load(open('data/prices/%s.json'%o['s']));S=o['S'];p=np.array(d['close'],float);N=len(p)
    f=lambda L,j:(np.all if j=='and' else np.any)([cond(c,d) for c in L],axis=0)
    B,X=f(S['e'],S['ej']),f(S['x'],S['xj'])
    warm=max([0]+[(int(s[1]) if s[0] not in('value','close') else 0)+(35 if s[0].startswith('macd') else 0) for c in S['e']+S['x'] for s in(c['l'],c['r'])])
    want=np.zeros(N,int);st=0
    for i in range(warm,N): st=(0 if X[i] else 1) if st else (1 if B[i] else 0); want[i]=st
    # cash/shares ledger instead of return compounding
    eq=[1.];hold=False;block=False;n=0;wins=0;ent=pk=0
    for t in range(1,N):
        if want[t-1]==0:block=False
        go=want[t-1]==1 and not block;fee=0
        if go and not hold:hold=True;ent=pk=p[t-1];fee=C+SL;n+=1
        elif not go and hold:
            hold=False;fee=C+T+SL;wins+=p[t-1]/ent-1-(2*C+2*SL+T)>0
        r=(p[t]/p[t-1]-1 if hold else 0)-fee;eq.append(eq[-1]*(1+r))
        if hold:
            pk=max(pk,p[t])
            if (S['stop'] and p[t]<=ent*(1-S['stop']/100)) or (S['tp'] and p[t]>=ent*(1+S['tp']/100)) or (S['trail'] and p[t]<=pk*(1-S['trail']/100)):block=True
    if hold: wins+=p[-1]/ent-1-(C+SL)>0
    eq=np.array(eq);r=eq[1:]/eq[:-1]-1;tot=eq[-1]-1;sh=r.mean()/r.std(ddof=1)*252**.5 if r.std() else 0;dd=(eq/np.maximum.accumulate(eq)-1).min()
    e=max(abs(tot-o['total']),abs(sh-o['sharpe']),abs(dd-o['mdd']));mx=max(mx,e)
    if e>1e-9 or n!=o['trades'] or (n and abs(wins/n-o['win'])>1e-9): bad+=1;print('DIFF',o['s'],o['i'],tot,o['total'],n,o['trades'],sh,o['sharpe'])
print('cases',24,'different',bad,'max error',mx)
