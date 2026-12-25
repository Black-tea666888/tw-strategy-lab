import json,sys,numpy as np
sys.argv=['x'];src=open('/tmp/ver.py').read().split('bad=0;mx=0')[0];exec(src)
J=json.load(open('/tmp/js3.json'));_s=ser
def ser(s,d):
    p=np.array(d['close'],float);k,n=s
    if k=='bias':return 100*(p-sma(p,n))/sma(p,n)
    if k=='chg':return np.r_[np.zeros(n),100*(p[n:]-p[:-n])/p[:-n]]
    if k=='streak':
        o=[0]
        for i in range(1,len(p)):
            j=i
            sg=np.sign(p[i]-p[i-1])
            while sg and j>0 and np.sign(p[j]-p[j-1])==sg:j-=1
            o.append(sg*(i-j))
        return np.array(o)
    return _s(s,d)
def cond(c,d):
    a,b=ser(c['l'],d),ser(c['r'],d);o=c['op']
    if o=='ge':return a>=b
    if o=='le':return a<=b
    g,l=a>b,a<b;return {'gt':g,'lt':l,'xa':g&np.r_[False,a[:-1]<=b[:-1]],'xb':l&np.r_[False,a[:-1]>=b[:-1]]}[o]
B,SE=C+SL,C+SL+T;bad=0
for o in J['out']:
    S=o['S'];d=json.load(open('data/prices/%s.json'%o['s']));c,op=d['close'],d['open'];N=len(c);SX=C+SL+(.001 if o['s'].startswith('SIM00') else T)
    b=np.all([cond(q,d) for q in S['e']],axis=0);x=np.any([cond(q,d) for q in S['x']],axis=0) if S['x'] else np.zeros(N,bool)
    warm=max([0]+[int(s[1]) for q in S['e']+S['x'] for s in(q['l'],q['r']) if s[0] not in('value','close','streak')])
    # event simulation: decide after each close whether we want to be in tomorrow
    want=[];inn=False;armed=True;ruleon=False;pos=False;lst=[];v=1.;mode=S['fill']=='open'
    for i in range(N):
        if i>0 and pos and not mode or i>0 and pos: pass
        # 1 exits that watch the price while holding through close i
        if inn and i>=first:
            pk=max(pk,c[i])
            if (S['stop'] and c[i]<=ent*(1-S['stop']/100)) or (S['tp'] and c[i]>=ent*(1+S['tp']/100)) or (S['trail'] and c[i]<=pk*(1-S['trail']/100)):
                hit=i;kill=True
            else:kill=False
        else:kill=False
        # 2 rule state
        if i>=warm:
            if not ruleon and b[i]:ruleon=True;r0=i;fresh=True
            elif ruleon and (x[i] or (S['hold'] and i-r0>=S['hold'])):ruleon=False
        if not ruleon:armed=True
        if kill:armed=False;kd=i
        elif not armed and not S['x'] and not S['hold'] and i>=warm and i>kd and b[i]:armed=True
        w=ruleon and armed
        want.append(int(w))
        if i==N-1:break
        if w and not inn:
            ei=i+1 if mode else i;ent=op[i+1] if mode else c[i];pk=ent;first=i+1;v*=c[i+1]/ent-B;inn=True
        elif inn and not w:
            exi=i+1 if mode else i;v*=1+((op[i+1]/c[i]-1) if mode else 0)-SX;lst.append([ei,exi]);inn=False
        elif inn:v*=c[i+1]/c[i]
    if inn:lst.append([ei,N-1])
    ok=abs(v-1-o['total'])<1e-9 and lst==o['list'] and want==o['held'] and want[:-1]==o['h0']
    if not ok:bad+=1;print('DIFF',o['s'],o['i'],v-1,o['total'],len(lst),len(o['list']),want==o['held'])
print('new-rule cases',len(J['out']),'different',bad)
# portfolio: independent dollar ledger
P=np.array([json.load(open('data/prices/%s.json'%s))['close'] for s in ['SIM2001','SIM2005','SIM2009','SIM0056']]);R=P[:,1:]/P[:,:-1]-1
for q in J['pf']:
    o=q['o'];sg=np.array(q['sg']);k,N=P.shape;h=np.zeros(k);cash=1.;eq=[1.];prev=np.zeros(k,bool)
    for t in range(1,N):
        act=sg[:,t-1]==1;tot=cash+h.sum();sched=t==1 or(o['rebalance'] and (t-1)%o['rebalance']==0)
        if sched or (act!=prev).any():
            raw=np.zeros(k)
            for i in np.where(act)[0]:
                if o['weighting']=='equal':raw[i]=1
                else:
                    z=np.r_[0,R[i]][max(1,t-60):t];raw[i]=1/np.sqrt(max((z.var() if len(z) else 0),1e-12))
            tg=np.minimum(o['maxW'],raw/raw.sum()) if raw.sum() else raw
            w=h/tot
            if sched:nw=tg
            else:
                nw=np.where(act,w,0);new=act&(nw<=1e-9);need=tg[new].sum();fr=1-nw.sum();sc=min(1,(fr if fr>1e-9 else 0)/need) if need>0 else 0;nw=np.where(new,tg*sc,nw)
            dlt=nw-w;fee=tot*(np.clip(dlt,0,None).sum()*B+np.clip(-dlt,0,None).sum()*SE);tot-=fee;h=nw*tot;cash=tot-h.sum()
        prev=act;h=h*(1+R[:,t-1]);eq.append(cash+h.sum())
    eq=np.array(eq);r=eq[1:]/eq[:-1]-1;j=np.array(q['rets']);sh=lambda r:r.mean()/r.std(ddof=1)*252**.5
    print('portfolio',o['weighting'],o['rebalance'],'equity err %.1e'%abs(eq-np.array(q['eq'])).max(),'returns err %.1e'%abs(r-j).max(),'sharpe %.3f'%sh(j))
