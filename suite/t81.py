# Settings map: "made money" means money in both views, and every setting is judged against simply holding. Prices, rule, fees, risk figure and holding are worked out again here.
import subprocess,time,re,math
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8641'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
F=[5,10,20,30,40,60]; S=[40,60,80,120,160,200]
def risk(r):
    m=sum(r)/len(r); sd=math.sqrt(sum((x-m)**2 for x in r)/(len(r)-1)); return m/sd*math.sqrt(252) if sd else 0
def rule(p,C,a,b,tax=.003):
    buy,sell=.001425+.0005,.001425+tax+.0005; e=1.0; had=0; R=[]
    for t in range(1,len(p)):
        y=t-1; on=y>=b-1 and (C[y+1]-C[y+1-a])/a>(C[y+1]-C[y+1-b])/b
        r=(p[t]/p[y]-1 if on else 0)-(buy if on and not had else 0)-(sell if had and not on else 0); e*=1+r; R.append(r); had=on
    return e-1,risk(R)
def cum(p):
    C=[0]
    for v in p: C.append(C[-1]+v)
    return C
nums=lambda s:[float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',s)]
near=lambda a,b,e=.0101:len(a)==len(b) and all(abs(x-y)<=e for x,y in zip(a,b))
SET="([v,m])=>{const a=document.getElementById('o-symbol'),b=document.getElementById('o-metric');a.value=v;b.value=m;b.dispatchEvent(new Event('change',{bubbles:true}))}"
ready="()=>{const e=document.querySelector('#o-relief');return !e.classList.contains('busy')&&e.innerText.length>20}"
seen=set()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
  for loc in ('zh-TW','en-US','zh-CN'):
   zh=loc!='en-US'; c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8641/#/optimize'); g.wait_for_timeout(2500)
   for sym in ('sim:0','sim:5','sim:4','real:SIM2004','real:SIM2001') if loc=='zh-TW' else ('sim:0','sim:5'):
    # the prices the strategy page exports are the input; everything else is worked out here
    g.evaluate("v=>{location.hash='#/strategy';const e=document.getElementById('s-symbol');e.value=v;e.dispatchEvent(new Event('change',{bubbles:true}))}",sym); g.wait_for_timeout(900)
    with g.expect_download() as d: g.evaluate("document.getElementById('s-dl-equity').click()")
    px=[float(l.split(',')[2]) for l in open(d.value.path()).read().strip().split('\n')[1:]]; C=cum(px)
    hold=(px[-1]/px[0]-1,risk([px[i+1]/px[i]-1 for i in range(len(px)-1)])); W={(a,z):rule(px,C,a,z) for a in F for z in S if z>a}; T=[v[0] for v in W.values()]; made=sum(v>0 for v in T)
    big3={(2+i*2,42+j*6):rule(px,C,2+i*2,42+j*6) for i in range(20) for j in range(20)}
    g.evaluate("location.hash='#/optimize'"); g.reload(); g.wait_for_timeout(2000)
    for m in ('total','sharpe'):
     k=m=='sharpe'; u=1 if k else 100; g.evaluate(SET,[sym,m]); g.wait_for_timeout(300); g.wait_for_function(ready,timeout=20000); n=f'{loc} {sym} {m}: '
     V=[v[k] for v in W.values()]; h=hold[k]; won=sum(v>h for v in V); seen.add((won>0)+(won==33)); big,small=g.inner_text('#o-money b'),g.inner_text('#o-money span')
     lo,hi=min(V)*u,max(V)*u; x=nums(big); w=([33,made] if zh else [made,33])
     ok(n+'made money, range, holding',x[:2]==w and near(x[2:4],[lo,hi],.51 if not k else .0051) and near(sorted(x[4:]),sorted([h*u]+([won] if won else []))),big)
     ok(n+'names the right figure',('報酬風險比' in big or '报酬风险比' in big or 'Return for risk' in big)==k)
     ok(n+'advice',(('幫不上' in small) or ('帮不上' in small) or ('does not help' in small))==(won==0),small)
     o=g.evaluate("[...document.querySelectorAll('#o-grid td.heat.won')].map(e=>e.dataset.a+'/'+e.dataset.b)"); ok(n+'outlined cells',sorted(o)==sorted(f'{a}/{z}' for (a,z),v in W.items() if v[k]>h),len(o))
     t=g.inner_text('#o-best'); ok(n+'outline is explained only when there is one',(('外框' in t) or ('Outlined' in t))==(0<won<33))
     s=g.inner_text('#o-relief .rl-say'); B=[v[k] for v in big3.values()]; w3=[400,sum(v[0]>0 for v in big3.values())]; q=nums(s.replace(' SIM','SIM').split('\n')[0].split('：' if zh else ':',1)[1]); ok(n+'3D count',q==(w3 if zh else w3[::-1])+[sum(v>h for v in B)],s)
     ok(n+'water is only about money',(('水面' in s) or ('water' in s))!=k)
     t=g.inner_text('.page.on'); ok(n+'language',not re.search('holding|made money' if zh else '[\u4e00-\u9fff]',t)); ok(n+'fits',g.evaluate('document.documentElement.scrollWidth<=innerWidth'))
    g.evaluate("document.querySelector('#o-relief canvas').focus({preventScroll:true})"); g.keyboard.press('ArrowLeft'); g.wait_for_timeout(200); s=g.inner_text('#o-relief .rl-say'); ok(f'{loc} {sym} a point says what holding gave',near(nums(s)[-1:],[hold[1]]),s)
   c.close()
  ok('both kinds of answer were tested',{0,1}<=seen,seen)
  b.close()
finally: srv.kill()
print('errs',errs)
