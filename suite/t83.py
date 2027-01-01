# Monthly plan: yearly figures recomputed from the price files with a separate method (Newton on the continuous rate), shown the same in the sentence and the cards.
import subprocess,time,re,json,math,datetime as D
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8643'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
pcts=lambda s:[float(x) for x in re.findall(r'(-?[\d.]+)%',s)]
SET="([i,v])=>{const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input'));e.dispatchEvent(new Event('change'))}"
num=lambda s:float(re.sub(r'[^0-9.\-]','',s))
def rate(pays,end,T):
    # Newton on the continuous rate g: the grown value is rising and convex in g, so starting high always converges
    q=[(a,(T-d).days/365.25) for d,a in pays]; g=2.0
    for _ in range(500):
        v=sum(a*math.exp(g*t) for a,t in q)-end; h=v/sum(a*t*math.exp(g*t) for a,t in q); g-=h
        if abs(h)<1e-13: break
    assert abs(sum(a*math.exp(g*t) for a,t in q)-end)<.01
    return (math.exp(g)-1)*100
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w in (('zh-TW',390),('zh-CN',390),('en-US',360),('en-US',1280)):
   g=b.new_page(locale=loc,viewport={'width':w,'height':844}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8643/#/dca'); g.wait_for_timeout(1800)
   for s in ('SIM2004','SIM2005','SIM2009','SIM0050'):
    d=json.load(open(f'{R}/data/prices/{s}.json')); P=d['close']; dt=d['dates']; n=len(P); T=D.date.fromisoformat(dt[-1])
    for yrs in (1,2,3):
      g.evaluate(SET,['dca-symbol',s]); g.evaluate(SET,['dca-yrs',str(yrs)]); g.wait_for_timeout(1000)
      st=max(0,n-yrs*252); pays=[(D.date.fromisoformat(dt[i]),10000) for i in range(st,n) if i==st or dt[i][:7]!=dt[i-1][:7]]
      C=[c.split('\n') for c in g.evaluate("[...document.querySelectorAll('#dca-cards .card')].map(c=>c.innerText)")]; say=g.inner_text('#dca-money')
      val=lambda k:num(g.evaluate("k=>document.querySelectorAll('#dca-cards .card')[k].querySelector('.v').innerText",k))
      inv=10000*len(pays); m=rate(pays,val(1),T); l=rate([(pays[0][0],inv)],val(4),T); q=pcts(say); a=pcts(' '.join(C[2])); z=pcts(' '.join(C[4]))
      ok(f'{loc} {w} {s} {yrs}y',val(0)==inv and len(q)==2 and abs(q[0]-m)<.06 and abs(q[1]-l)<.06 and a[1]==q[0] and z[1]==q[1] and '-0.0%' not in say,(round(m,2),round(l,2),q,a,z))
   if loc.startswith('en'): ok('no Chinese',not re.search('[一-鿿]',g.inner_text('.page.on')))
   else: ok('translated','a year' not in g.inner_text('.page.on') and 'Per year' not in say and 'yearly' not in g.inner_text('.page.on'))
   g.evaluate(SET,['dca-amt','0']); g.wait_for_timeout(250); tx=g.inner_text('.page.on'); ok('nothing invested: no yearly figure',not any(x in tx for x in ('NaN','Infinity','null')) and g.inner_text('#dca-money')=='')
   ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=w)
  # a flat price: both ways end near zero a year; a short series gives no yearly figure
  r=g.evaluate("""()=>{const src=[...document.scripts].map(s=>s.textContent).join('\\n'),m=src.match(/function yearlyRate[\\s\\S]*?\\n  }/)[0],f=new Function(m+';return yearlyRate')();
    return [f([{date:'2024-01-01',amt:100}],'2026-01-01',121),f([{date:'2024-01-01',amt:50},{date:'2025-01-01',amt:50}],'2026-01-01',100),f([{date:'2025-10-01',amt:100}],'2026-01-01',150),f([],'2026-01-01',0)]}""")
  ok('known answers',abs(r[0]-.1)<.0005 and abs(r[1])<1e-6 and r[2] is None and r[3] is None,r)
  b.close()
finally: srv.kill()
print('errs',errs)
