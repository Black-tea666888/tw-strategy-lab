# Scenario page: the rule is judged against simply holding the same prices. Prices, rule, fees and holding are all worked out again here.
import subprocess,time,re,math
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8640'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
M=0xffffffff
def rng(a):
    a&=M
    while True:
        a=(a+0x6D2B79F5)&M; t=((a^(a>>15))*(1|a))&M; t=((t+(((t^(t>>7))*(61|t))&M))&M)^t; yield ((t^(t>>14))&M)/4294967296
def prices(seed):
    r=rng(seed*31+1); p=[100.0]
    for _ in range(749):
        u,v=max(next(r),1e-12),next(r); p.append(p[-1]*math.exp(.0006+.012*math.sqrt(-2*math.log(u))*math.cos(2*math.pi*v)))
    return p
def drop(e):
    k,m=e[0],0
    for v in e: k=max(k,v); m=min(m,v/k-1)
    return m
def rule(p,st,a,b):
    avg=lambda t,n:sum(p[t-n+1:t+1])/n; buy,sell=.001425+.0005,.001425+.003+.0005; e=[1.0]; had=0
    for t in range(1,len(p)):
        y=t-1; on=(y>=b-1 and avg(y,a)>avg(y,b)) if st=='sma' else (y>=a and p[y]>p[y-a])
        r=(p[t]/p[y]-1 if on else 0)-(buy if on and not had else 0)-(sell if had and not on else 0); e.append(e[-1]*(1+r)); had=on
    return e
def q(v,x):
    v=sorted(v); k=(len(v)-1)*x; i=math.floor(k); return v[i]+(v[math.ceil(k)]-v[i])*(k-i)
def expect(st,a,b,n):
    P=[prices(7+k*7919) for k in range(n)]; E=[rule(p,st,a,b) for p in P]; T=[e[-1]-1 for e in E]; H=[p[-1]/p[0]-1 for p in P]
    return dict(n=n,pos=sum(x>0 for x in T),hpos=sum(x>0 for x in H),beat=sum(x>y for x,y in zip(T,H)),calm=sum(drop(e)>drop(p)+1e-9 for e,p in zip(E,P)),med=q(T,.5),hmed=q(H,.5),low=q(T,.1),hlow=q(H,.1),H=H)
pc=lambda x:'%.2f%%'%(x*100)
nums=lambda s:[float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',s)]
near=lambda a,b:len(a)==len(b) and all(abs(x-y)<=.011 for x,y in zip(a,b))
W=expect('sma',20,60,50); Z=expect('momentum',250,0,25)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','en-US','zh-CN'):
   c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8640/#/robust'); g.wait_for_timeout(3000); zh=loc!='en-US'
   def check(name,w):
     big,small=g.inner_text('#r-money b'),g.inner_text('#r-money span')
     ok(f'{loc} {name}: headline',nums(big)==([w['n'],w['pos']] if zh else [w['pos'],w['n']])+([w['beat']] if w['beat'] else []),big)
     ok(f'{loc} {name}: typical, holding, bad case, drops',near(nums(small),[w['med']*100,w['hmed']*100,w['low']*100]+([w['n'],w['calm']] if zh else [w['calm'],w['n']])),small)
     v=g.evaluate("[...document.querySelectorAll('#r-cards .card')].map(c=>c.querySelector('.v').textContent+' '+c.querySelector('.s').textContent)"); n=w['n']; pr=lambda k:float('%d'%math.floor(100*k/n+.5))
     ok(f'{loc} {name}: cards',len(v)==4 and nums(v[0])==[pr(w['pos']),pr(w['hpos'])] and nums(v[1])==[pr(w['beat'])]+([n,w['beat']] if zh else [w['beat'],n]) and near(nums(v[2]),[w['med']*100,w['hmed']*100]) and near(nums(v[3]),[w['low']*100,w['hlow']*100]),v)
   check('usual rule',W)
   t=g.inner_text('.page.on'); ok(loc+' says prices tend to rise',{'zh-TW':'大多會漲','zh-CN':'大多会涨','en-US':'tend to rise'}[loc] in t)
   if zh: ok(loc+' translated',not re.search('holding|better than|middle',t))
   else: ok('no Chinese',not re.search('[\u4e00-\u9fff]',t))
   # grey line: the middle of holding, inside the picture; a tapped scenario says what holding gave
   y=g.evaluate("v=>{const f=document.getElementById('r-fan')._fan,c=document.getElementById('r-fan');return [f.Y(v),c.clientHeight]}",1+W['hmed']); ok('holding line is inside the picture',0<y[0]<y[1]-20,y)
   px=g.evaluate("v=>{const c=document.getElementById('r-fan'),f=c._fan,d=devicePixelRatio,k=c.getContext('2d').getImageData(Math.round((f.R-1.5)*d),Math.round((f.Y(v)-4)*d),1,Math.round(8*d)).data;let m=0;for(let i=0;i<k.length;i+=4){const s=Math.max(k[i],k[i+1],k[i+2])-Math.min(k[i],k[i+1],k[i+2]);if(s<45&&k[i]>150)m++}return m}",1+W['hmed']); ok('grey line ends at the middle of holding',px>0,px)
   g.evaluate("document.getElementById('r-fan').focus()"); g.keyboard.press('ArrowRight'); g.wait_for_timeout(150); g.keyboard.press('ArrowRight'); g.wait_for_timeout(150); s=g.inner_text('#r-fan-note'); ok('scenario 2 says what holding gave',nums(s)[0]==2 and abs(nums(s)[-1]-W['H'][1]*100)<.011,s)
   g.evaluate("document.querySelector('.page.on details.deep').open=true"); g.wait_for_timeout(300); r=g.evaluate("[...document.querySelectorAll('#r-seeds tbody tr')].map(r=>parseFloat(r.lastElementChild.textContent))"); ok('table lists holding for every scenario',near(sorted(r),sorted(x*100 for x in W['H'])),len(r))
   ok('fits the phone',g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
   g.evaluate("(()=>{const s=(i,v)=>{const e=document.getElementById(i);e.value=v;for(const n of ['input','change'])e.dispatchEvent(new Event(n,{bubbles:true}))};s('r-strategy','momentum');s('r-a',250);s('r-n',25);document.getElementById('r-run').click()})()"); g.wait_for_timeout(2500)
   check('another rule',Z); c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
