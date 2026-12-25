# Easy to see and easy to use: living previews, continue where you left off, one box finds everything, and a rule that trades by itself (re-worked independently).
import subprocess,time,re,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8630'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
INK="c=>{const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=16)if(d[i])n++;return n}"
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
  g.goto('http://localhost:8630/#/home'); g.wait_for_timeout(1800); url=lambda:g.evaluate('location.hash')
  ok('a new visitor sees no "continue"',not g.is_visible('#h-back')); y=g.evaluate("document.querySelector('.tasks').getBoundingClientRect().top+scrollY"); ok('tools start on the first screens of a phone',y<760,round(y)); ok('3D relief comes after the tools',g.evaluate("document.querySelector('#h-relief').getBoundingClientRect().top>document.querySelector('.tasks').getBoundingClientRect().bottom"))
  for t in (500,900,1300): g.evaluate("y=>scrollTo({top:y,behavior:'instant'})",t); g.wait_for_timeout(1400)
  ink=g.eval_on_selector_all('.tasks canvas','(l)=>l.map('+INK+')'); ok('six previews are drawn',len(ink)==6 and min(ink)>200,ink); ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=390)
  # one box
  for q,want in (('SIM2003','#/stock'),('模擬交易','#/paper'),('定期定額','#/dca'),('每月投 8000','#/dca'),('每月投資1.5萬','#/dca')):
      g.evaluate("location.hash='#/home'"); g.wait_for_timeout(500); g.fill('#nl-home-in',q); g.wait_for_timeout(350); chip=g.inner_text('#nl-home-find'); g.press('#nl-home-in','Enter'); g.wait_for_timeout(700); ok(f'"{q}" goes to the right place',url()==want and chip,(chip.replace('\n',' / '),url()))
      if want=='#/stock': ok('the right stock','SIM2003' in g.inner_text('.page.on h1')+g.inner_text('.page.on')[:200])
      if q=='每月投 8000': ok('with the amount',g.input_value('#dca-amt')=='8000')
      if q=='每月投資1.5萬': ok('1.5萬 is 15,000',g.input_value('#dca-amt')=='15000')
  g.evaluate("location.hash='#/home'"); g.wait_for_timeout(500); g.fill('#nl-home-in','asdfqwer'); g.wait_for_timeout(350); ok('nonsense finds nothing',not g.is_visible('#nl-home-find'))
  # a rule trades by itself
  g.fill('#nl-home-in','5日均線在20日均線之上買進，5日均線跌破20日均線賣出'); g.press('#nl-home-in','Enter'); g.wait_for_timeout(1500); ok('still builds strategies',url()=='#/builder',g.inner_text('#bd-plain')); S=json.loads(g.evaluate("localStorage.getItem('twlab-bd-draft')"))['s']; ok('rule as expected',S['e'][0]['op']=='gt' and S['x'][0]['op']=='xb',S)
  g.evaluate("window.__e=[];['touchstart','mousedown','mouseup','click'].forEach(n=>document.addEventListener(n,e=>__e.push([n,e.target.id||e.target.className||e.target.nodeName,Math.round(e.target.getBoundingClientRect().top)]),true))"); g.fill('#ba-amt','500'); g.tap('#ba-go'); ok('tiny amount refused',url()=='#/builder',(url(),g.evaluate('window.__e'))); g.fill('#ba-amt','600000'); g.select_option('#ba-sym','SIM2008'); g.tap('#ba-go'); g.wait_for_timeout(700); ok('one tap starts it in the practice account',url()=='#/paper' and g.is_visible('#pt-auto') and 'SIM2008' in g.inner_text('#pt-auto') and g.input_value('#pt-symbol')=='SIM2008')
  for _ in range(12): g.tap('#pt-auto [data-days="5"]'); g.wait_for_timeout(120)
  st=json.loads(g.evaluate("localStorage.getItem('twlab-paper-v2')")); H=st['floor']['hist']['SIM2008']; ok('sixty days were run',len(H)==60 and st['floor']['day']==60,(len(H),st['floor']['day'])); ok('only the last message stays',g.locator('.toast:not(.out)').count()<=2)
  D=json.load(open('/home/claude/tw-strategy-lab/data/prices/SIM2008.json')) if __import__('os').path.exists('/home/claude/tw-strategy-lab/data/prices/SIM2008.json') else json.loads(g.evaluate("fetch('data/index.json').then(r=>r.json()).then(i=>fetch(i.symbols.find(s=>s.symbol=='SIM2008').file)).then(r=>r.text())"))
  C=D['close']+[h[4] for h in H]; n0=len(D['close']); sma=lambda t,n:sum(C[t-n+1:t+1])/n; held=[False]*len(C); on=False
  for t in range(20,len(C)):
      if not on and sma(t,5)>sma(t,20): on=True
      elif on and sma(t,5)<sma(t,20) and sma(t-1,5)>=sma(t-1,20): on=False
      held[t]=on
  want=[]; pos=False
  for d in range(60):
      w=held[n0+d-1]
      if w!=pos: want.append(('buy' if w else 'sell',H[d][0],H[d][1])); pos=w
  got=[(f['side'],f['date'],round(f['px'],2)) for f in reversed(st['fills']) if f['sym']=='SIM2008']; ok('every trade matches a separate calculation, at that day\'s opening price',got==[(a,b_,round(c_,2)) for a,b_,c_ in want] and len(got)>=1,(len(got),got[:3],want[:3]))
  a=st['auto'][0]; flow=sum((-1 if f['side']=='buy' else 1)*f['px']*f['qty']-f['fee'] for f in st['fills']); q=st['pos'].get('SIM2008',{}).get('qty',0); pl=flow+q*H[-1][4]; ok('its profit is right',abs(a['flow']-flow)<.01 and a['qty']==q and f'{abs(round(pl)):,}' in g.inner_text('#pt-auto'),round(pl)); ok('never spends more than allowed',all(f['px']*f['qty']<=600000 for f in st['fills'] if f['side']=='buy'))
  k=len(st['fills']); g.reload(); g.wait_for_timeout(1500); ok('still trading after a reload',g.is_visible('#pt-auto')); g.tap('#pt-auto [data-stop]'); g.wait_for_timeout(200); ok('stop works',not g.is_visible('#pt-auto')); g.tap('#fl-go'); g.wait_for_timeout(500); g.tap('#fl-skip'); g.wait_for_timeout(400); s2=json.loads(g.evaluate("localStorage.getItem('twlab-paper-v2')")); ok('skip to the close',s2['floor']['step']==3240 and s2['floor']['day']==61 and len(s2['fills'])==k,(s2['floor']['step'],s2['floor']['day']))
  # continue
  g.evaluate("location.hash='#/home'"); g.wait_for_timeout(700); t=g.inner_text('#h-back'); ok('home offers to continue','上次的策略' in t and '模擬帳戶' in t and '第 61 天' in t,t.replace('\n',' | ')); g.tap('#h-back a[href="#/paper"]'); g.wait_for_timeout(500); ok('and goes there',url()=='#/paper')
  e=b.new_page(locale='en-US',viewport={'width':1280,'height':900}); e.route('**/gstatic.com/**',lambda r:r.abort()); e.on('pageerror',lambda x:errs.append(str(x))); e.goto('http://localhost:8630/#/home'); e.wait_for_timeout(1500); ok('relief stays beside the text on a computer',e.evaluate("document.querySelector('.hero:not(.hero2) .hero-viz')!==null")); ok('English only',not re.search('[\u4e00-\u9fff]',e.inner_text('.page.on'))); e.fill('#nl-home-in','monthly 3000'); e.wait_for_timeout(350); ok('English sentence too','3,000' in e.inner_text('#nl-home-find'))
  e.set_viewport_size({'width':820,'height':1100}); e.wait_for_timeout(500); e.evaluate("location.hash='#/learn'"); e.wait_for_timeout(300); e.evaluate("location.hash='#/home'"); e.wait_for_timeout(600); ok('tablet order',e.evaluate("document.querySelector('.hero2 .hero-viz')!==null&&document.documentElement.scrollWidth<=820"))
  b.close()
finally: srv.kill()
print('errs',errs)
