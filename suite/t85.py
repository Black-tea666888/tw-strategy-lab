# Sentences tell the truth: the biggest drop on Period analysis shows its own dates; a rule whose trades all lost never claims a winning "best trade".
import subprocess,time,re,random
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8645'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
SET="([i,v])=>{const s=document.getElementById(i);s.value=v;s.dispatchEvent(new Event('change',{bubbles:true}))}"
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('en-US','zh-TW','zh-CN'):
   g=b.new_page(locale=loc,reduced_motion='reduce',viewport={'width':1200,'height':900}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8645/#/analyze'); g.wait_for_timeout(1800); g.click('#an-tool [data-t=day]'); random.seed(7); diff=0; bad=[]
   for sym in ('SIMIDX','SIM2001','SIM2005','SIM2007','SIM2012','SIM0050'):
      g.evaluate(SET,['an-symbol',sym]); D=g.evaluate("s=>fetch('data/prices/'+s+'.json').then(r=>r.json())",sym); C=D['close']; T=D['dates']; n=len(C); g.evaluate("document.getElementById('an-chart').scrollIntoView({block:'center',behavior:'instant'})"); g.wait_for_timeout(150); box=g.locator('#an-chart').bounding_box()
      for _ in range(6):
         x0=random.uniform(90,box['width']-260); x1=x0+random.uniform(50,240); y=box['y']+120
         g.mouse.move(box['x']+x0,y); g.mouse.down(); g.mouse.move(box['x']+x1,y,steps=3); g.mouse.up(); g.wait_for_timeout(60)
         s,e=[T.index(d) for d in re.findall(r'\d{4}-\d\d-\d\d',g.inner_text('#an-title'))]; k=max(0,s-1); pk=C[k]; pi=a=z=k; m=0
         for i in range(s,e+1):
            if C[i]>pk: pk=C[i]; pi=i
            if C[i]/pk-1<m: m=C[i]/pk-1; a=pi; z=i
         lo=min(range(s,e+1),key=lambda i:C[i]); diff+=lo!=z
         card=g.evaluate("document.querySelectorAll('#an-cards .card')[1].innerText").replace('\n',' '); want=f'{T[a]} → {T[z]}' if m<0 else ''
         if f'{m*100:.2f}%' not in card or want not in card: bad.append((sym,T[s],T[e],want,card))
         f=g.inner_text('#an-find')
         if re.search(r'(below its (60|20)-day average|[均]?[線线]) *-\d|-[\d.]+% below',f): bad.append((sym,f))
   ok(f'{loc}: biggest drop shows its own start and end in 36 periods',not bad and diff>=5,(diff,bad[:2]))
   if loc=='en-US': ok('no Chinese in English',not re.search('[\u4e00-\u9fff]',g.inner_text('.page.on')))
   # every ready-made rule on every market
   g.goto('http://localhost:8645/#/builder'); g.wait_for_timeout(1200)
   R=g.evaluate("""async()=>{const out=[],y=document.getElementById('bd-symbol'),q=document.getElementById('bd-preset'),ch=e=>e.dispatchEvent(new Event('change',{bubbles:true}));
     for(const pr of [...q.options].map(o=>o.value).filter(Boolean)){q.value=pr;ch(q);for(const v of [...y.options].map(o=>o.value)){y.value=v;ch(y);document.getElementById('bd-run').click();await new Promise(r=>setTimeout(r,5));
      const rt=[...document.querySelectorAll('#bd-trades tbody tr')].map(r=>r.children[5]&&parseFloat(r.children[5].textContent.replace(/[^0-9.\\-]/g,'')));out.push([pr,v,[...document.querySelectorAll('#bd-ins .ins span')].map(e=>e.textContent),rt])}}return out}""")
   W={'en-US':('No trade made money','Every trade made money','The only trade'),'zh-TW':('沒有一筆交易賺錢','每一筆交易都賺錢','只有一筆交易'),'zh-CN':('没有一笔交易赚钱','每一笔交易都赚钱','只有一笔交易')}[loc]
   txt=[' '.join(r[2]) for r in R]; ok(f'{loc}: no "+-" in {len(R)} results',len(R)>100 and not any('+-' in x for x in txt),[x[:90] for x in txt if '+-' in x][:2])
   cnt=[sum(w in x for x in txt) for w in W]; ok(f'{loc}: all lost, all won and single trade said in words',cnt[0]>0 and cnt[1]>0,cnt)
   L=[(r,x) for r,x in zip(R,txt) if W[0] in x and len(r[3])>1 and None not in r[3]]; ok(f'{loc}: smallest loss is the best of the trade list',L and all(max(r[3])<=0 and f'{max(r[3]):.2f}%' in x for r,x in L),[(r[3],x[:80]) for r,x in L[:1]])
   g.close()
  # phone: the label on the chart stays clear of the Replay button for every trade
  g=b.new_page(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8645/#/builder'); g.wait_for_timeout(1200)
  g.evaluate(SET,['bd-preset','0']); g.evaluate(SET,['bd-symbol','real:SIM2002']); g.evaluate("document.getElementById('bd-run').click()"); g.wait_for_timeout(500)
  Q=g.evaluate("(()=>{const cv=document.getElementById('bd-chart'),x=document.getElementById('bd-replay').getBoundingClientRect().left-cv.getBoundingClientRect().left,out=[];document.querySelectorAll('#bd-ins .ins.go').forEach(e=>{e.click();out.push([cv._lab,cv._labR,x])});return out})()")
  ok('phone: chart label clear of the Replay button',len(Q)>=3 and all(l>0 and r<x for l,r,x in Q),Q)
  b.close()
finally: srv.kill()
print('errs',errs)
