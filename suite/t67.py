# Charts: two fingers zoom every chart and keep the days under the fingers; back closes what is open; the menu can be dragged shut.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8628'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
G="i=>{const g=document.getElementById(i)._g;return [g.a,g.b,g.L,g.R]}"
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); cd=c.new_cdp_session(pg)
  pg.goto('http://localhost:8628/#/home'); pg.wait_for_timeout(1500); url=lambda:pg.evaluate('location.hash')
  def go(h): pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(900)
  def T(ty,*pt): cd.send('Input.dispatchTouchEvent',{'type':ty,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in enumerate(pt)]}); pg.wait_for_timeout(18)
  def pinch(i,x1,x2,y1,y2):
      pg.evaluate("i=>document.getElementById(i).scrollIntoView({behavior:'instant',block:'center'})",i); pg.wait_for_timeout(200); r=pg.locator('#'+i).bounding_box(); y=r['y']+r['height']/2; g0=pg.evaluate(G,i)
      T('touchStart',(r['x']+x1,y)); T('touchStart',(r['x']+x1,y),(r['x']+x2,y))
      for k in range(1,9): T('touchMove',(r['x']+x1+(y1-x1)*k/8,y),(r['x']+x2+(y2-x2)*k/8,y))
      T('touchEnd'); pg.wait_for_timeout(500); g=pg.evaluate(G,i); day=lambda g,x:g[0]+(x-g[2])/(g[3]-g[2])*(g[1]-g[0]); return g0,g,abs(day(g0,x1)-day(g,y1)),abs(day(g0,x2)-day(g,y2))
  for h,i in (('builder','bd-chart'),('stock','st-chart'),('dca','dca-chart'),('compare','c-chart'),('strategy','s-chart'),('portfolio','p-chart')):
      go(h); g0,g,e1,e2=pinch(i,170,230,110,290); w=g0[1]-g0[0]; ok(f'{h}: pinch zooms and days stay under the fingers',g[1]-g[0]<w*.5 and e1<w*.02 and e2<w*.02,(g0[:2],g[:2],round(e1,1),round(e2,1)))
      ok(f'{h}: page itself not zoomed',pg.evaluate('visualViewport.scale')==1)
      _,m,_,_=pinch(i,150,250,80,180); ok(f'{h}: two fingers move it',m[0]>g[0] and abs((m[1]-m[0])-(g[1]-g[0]))<=max(3,(g[1]-g[0])*.04),m[:2])
      _,o,_,_=pinch(i,60,330,190,214); ok(f'{h}: pinching in shows everything',o[:2]==g0[:2],o[:2])
      if h=='stock':
          pinch(i,170,230,110,290); ok('stock: lower chart follows',pg.evaluate(G,'st-low')[:2]==pg.evaluate(G,'st-chart')[:2]!=g0[:2]); pg.tap('#st-chart ~ .zreset'); pg.wait_for_timeout(200); ok('stock: show all button',pg.evaluate(G,'st-low')[:2]==g0[:2] and not pg.is_visible('#st-chart ~ .zreset'))
          pinch(i,170,230,110,290); pg.evaluate("document.querySelectorAll('.page.on .seg button').forEach(b=>{if(/3|6/.test(b.textContent)&&!window.__c){window.__c=1;b.click()}})"); pg.wait_for_timeout(300); g=pg.evaluate("document.getElementById('st-chart')._z"); ok('stock: choosing another period drops the zoom',not g)
      if h=='strategy':
          pinch(i,170,230,110,290); ok('backtest: figures follow the zoom',pg.is_visible('#s-zoomreset')); pg.tap('#s-zoomreset'); pg.wait_for_timeout(300); ok('backtest: reset',pg.evaluate(G,i)[:2]==g0[:2])
  # hold-then-slide on a chart that used to ignore it
  go('stock'); pg.evaluate("document.getElementById('st-chart').scrollIntoView({behavior:'instant',block:'center'})"); pg.wait_for_timeout(200); r=pg.locator('#st-chart').bounding_box(); y=r['y']+130; g0=pg.evaluate(G,'st-chart'); T('touchStart',(r['x']+120,y)); pg.wait_for_timeout(600)
  for x in range(130,250,15): T('touchMove',(r['x']+x,y))
  T('touchEnd'); pg.wait_for_timeout(400); g=pg.evaluate(G,'st-chart'); ok('hold then slide zooms',g[1]-g[0]<(g0[1]-g0[0])*.6,g[:2])
  # back gesture
  go('home'); go('markets'); vis=lambda q:pg.is_visible(q)
  for n,op,q in (('menu',lambda:pg.tap('#tab-more'),'#msheet .ms-in'),('AI panel',lambda:pg.tap('#ai-fab'),'#ai-panel'),('search from the menu',lambda:(pg.tap('#tab-more'),pg.wait_for_timeout(300),pg.tap('#ms-search')),'#cmd-in')):
      op(); pg.wait_for_timeout(400); a=vis(q); pg.go_back(); pg.wait_for_timeout(400); ok('back closes the '+n,a and not vis(q) and not vis('#msheet .ms-in') and url()=='#/markets',(a,url()))
  pg.go_back(); pg.wait_for_timeout(500); ok('then back leaves the page as usual',url()=='#/home',url())
  go('markets'); pg.tap('#tab-more'); pg.wait_for_timeout(300); pg.tap('#msheet a[href="#/dca"]'); pg.wait_for_timeout(600); a=url(); pg.go_back(); pg.wait_for_timeout(500); ok('a link in the menu costs one step back',a=='#/dca' and url()=='#/markets',(a,url()))
  pg.tap('#tab-more'); pg.wait_for_timeout(300); pg.tap('#ms-x'); pg.wait_for_timeout(300); pg.go_back(); pg.wait_for_timeout(500); ok('closing by button leaves no extra step',url()=='#/home',url())
  go('markets'); pg.tap('#tab-more'); pg.wait_for_timeout(300); pg.tap('#ms-search'); pg.wait_for_timeout(300); pg.keyboard.type('定期定額'); pg.keyboard.press('Enter'); pg.wait_for_timeout(700); a=url(); pg.go_back(); pg.wait_for_timeout(500); ok('search result opens and one step back returns',a=='#/dca' and url()=='#/markets',(a,url()))
  # drag shut
  pg.tap('#tab-more'); pg.wait_for_timeout(300); r=pg.locator('#msheet .ms-in').bounding_box(); y=r['y']+20
  T('touchStart',(195,y)); [T('touchMove',(195,y+d)) for d in range(10,60,10)]; pg.wait_for_timeout(300); T('touchEnd'); pg.wait_for_timeout(400); ok('a small drag springs back',vis('#msheet .ms-in') and pg.locator('#msheet .ms-in').bounding_box()['y']==r['y'])
  T('touchStart',(195,y)); [T('touchMove',(195,y+d)) for d in range(10,220,15)]; T('touchEnd'); pg.wait_for_timeout(500); ok('a long drag closes it',not vis('#msheet .ms-in') and url()=='#/markets')
  pg.tap('#tab-more'); pg.wait_for_timeout(300); ok('and it opens again in place',pg.locator('#msheet .ms-in').bounding_box()['y']==r['y']); ok('no sideways scroll',pg.evaluate('document.documentElement.scrollWidth')<=390)
  # dragging a slider: numbers never fall back to zero, an open explanation stays open
  c2=b.new_context(locale='zh-TW',viewport={'width':390,'height':844}); m=c2.new_page(); m.route('**/gstatic.com/**',lambda r:r.abort()); m.on('pageerror',lambda e:errs.append(str(e))); m.goto('http://localhost:8628/#/strategy'); m.wait_for_timeout(2500); m.click('#s-cards .card.act:nth-child(2)'); m.wait_for_timeout(200)
  v=m.evaluate('''()=>new Promise(d=>{const e=document.getElementById('s-a'),out=[],q=()=>[...document.querySelectorAll('#s-cards .v')].map(x=>x.textContent).join('|');let k=0;const f=()=>{if(k++<12){e.value=+e.value+1;e.dispatchEvent(new Event('input',{bubbles:true}))}out.push(q());k<75?requestAnimationFrame(f):d(out)};f()})'''); tail=[x for i,x in enumerate(v) if x!=v[i-1]] ; ok('numbers settle once',len(set(v[25:]))==1,len(set(v[25:]))); ok('open explanation stays open',m.evaluate("document.querySelector('#s-cards .card:nth-child(2)').classList.contains('open')"))
  live=m.inner_text('#s-cards'); a_=m.evaluate("document.getElementById('s-a').value"); m.evaluate("location.hash='#/home'"); m.wait_for_timeout(300); m.evaluate("location.hash='#/strategy'"); m.wait_for_timeout(1500); m.click('#s-cards .card.act:nth-child(2)'); m.wait_for_timeout(200); ok('same figures as a fresh page',m.inner_text('#s-cards')==live)
  # computer: trackpad
  d=b.new_page(locale='en-US',viewport={'width':1280,'height':900}); d.route('**/gstatic.com/**',lambda r:r.abort()); d.on('pageerror',lambda e:errs.append(str(e))); d.goto('http://localhost:8628/#/stock'); d.wait_for_timeout(1500); r=d.locator('#st-chart').bounding_box(); d.mouse.move(r['x']+r['width']/2,r['y']+100); g0=d.evaluate(G,'st-chart'); d.keyboard.down('Control'); [d.mouse.wheel(0,-30) for _ in range(4)]; d.keyboard.up('Control'); d.wait_for_timeout(200); g=d.evaluate(G,'st-chart'); ok('trackpad pinch zooms',g[1]-g[0]<(g0[1]-g0[0])*.6,g[:2]); d.mouse.wheel(120,0); d.wait_for_timeout(200); ok('sideways swipe moves',d.evaluate(G,'st-chart')[0]>g[0]); ok('button is English',d.inner_text('#st-chart ~ .zreset')=='Show all days')
  n=d.evaluate('history.length'); d.click('#cmd-btn'); d.wait_for_timeout(200); d.keyboard.press('Escape'); ok('no history steps on a computer',d.evaluate('history.length')==n)
  b.close()
finally: srv.kill()
print('errs',errs)
