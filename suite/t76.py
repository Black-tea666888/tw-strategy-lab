# Backtest: months multiply up to the total, trade bars equal the trade table, one highlight at a time, no jumping. Monthly plan: each bar recomputed from the purchase table.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8636'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
num=lambda s:float(re.sub(r'[^0-9.\-]','',s))
CARD="(i,k)=>document.querySelectorAll('#'+i+' .card')[k].querySelector('.v').innerText"
ROWS="id=>[...document.querySelectorAll('#'+id+' tbody tr')].map(r=>[...r.cells].map(c=>c.innerText.trim()))"
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w in (('zh-TW',390),('en-US',360),('zh-TW',1280)):
   g=b.new_page(locale=loc,viewport={'width':w,'height':900}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8636/#/strategy'); g.wait_for_timeout(1700); g.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); g.wait_for_timeout(300)
   syms=g.evaluate("[...document.getElementById('s-symbol').options].map(o=>o.value)")
   for st,sy in (('sma',syms[0]),('donchian',syms[2]),('momentum',syms[-1]),('sma',syms[-3])):
      g.select_option('#s-symbol',sy); g.select_option('#s-strategy',st); g.wait_for_timeout(1100)
      m=g.evaluate("document.getElementById('s-months')._cells.map(c=>[c.a,c.b,c.v])"); pr=1
      for c in m: pr*=1+c[2]
      tot=num(g.evaluate(f"({CARD})('s-cards',0)")); ok(f'{loc} {w} {sy} {st}: months multiply to the total',abs((pr-1)*100-tot)<.011 and m[0][0]==0 and all(m[i][1]==m[i+1][0] for i in range(len(m)-1)),(round((pr-1)*100,2),tot))
      bars=g.evaluate("document.getElementById('s-bars')._b.items.map(x=>[x.a,x.b,x.v*100])"); tr=g.evaluate(ROWS,'s-trades'); tr=[r for r in tr if len(r)>6]
      ok('bars equal the trade table',len(bars)==len(tr) and all(any(int(num(r[1]))==x[0] and int(num(r[2]))==x[1] and abs(num(r[6])-x[2])<.006 for r in tr) for x in bars),len(bars))
   y0=g.evaluate("(()=>{document.getElementById('s-bars').scrollIntoView({block:'center',behavior:'instant'});return scrollY})()"); g.wait_for_timeout(200); g.locator('#s-bars').click(position={'x':150,'y':90}); g.wait_for_timeout(500)
   ok('tap reads a trade, page stays',g.evaluate("document.getElementById('s-bars')._sel")>=0 and abs(g.evaluate('scrollY')-y0)<3 and g.evaluate("!!document.getElementById('s-chart')._mark"),g.inner_text('#s-bars-note'))
   g.evaluate("document.querySelectorAll('#s-months .mc')[9].click()"); g.wait_for_timeout(200); ok('month takes over from the trade',g.evaluate("document.getElementById('s-bars')._sel")==-1 and g.evaluate("document.querySelectorAll('#s-months [aria-pressed=true]').length")==1 and g.evaluate("(()=>{const m=document.getElementById('s-chart')._mark,c=document.getElementById('s-months')._cells[9];return m&&m.a===c.a&&m.b===c.b})()"),g.inner_text('#s-months-note'))
   g.focus('#s-bars'); g.keyboard.press('ArrowRight'); g.wait_for_timeout(150); ok('arrow key reads the first trade, month lets go',g.evaluate("document.getElementById('s-bars')._sel")==0 and g.evaluate("document.querySelectorAll('#s-months [aria-pressed=true]').length")==0); g.keyboard.press('Escape'); g.wait_for_timeout(100); ok('escape clears',g.evaluate("!document.getElementById('s-chart')._mark"))
   ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=w)
   if loc=='en-US': ok('no Chinese',not re.search('[\u4e00-\u9fff]',g.inner_text('.page.on')))
   g.evaluate("location.hash='#/dca'"); g.wait_for_timeout(1200); g.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)")
   for amt,fr in (('10000',False),('3000',True),('500',False),('0',False)):
      g.fill('#dca-amt',amt); g.dispatch_event('#dca-amt','change'); (g.check if fr else g.uncheck)('#dca-frac'); g.wait_for_timeout(1100)
      v=g.evaluate("document.getElementById('dca-bars')._b.items.map(x=>x.v)"); rows=[r for r in g.evaluate(ROWS,'dca-table') if len(r)==5][::-1]
      last=num(re.findall(r'[\d,]+\.\d+',g.evaluate("document.querySelectorAll('#dca-cards .card')[3].innerText"))[-1])
      want=[num(r[2])*last/num(r[3])-1 for r in rows]; ok(f'{amt} {fr}: bars recomputed from the purchases',len(v)==len(want) and all(abs(a-c)<.004 for a,c in zip(v,want)),(len(v),g.inner_text('#dca-bars-note')))
   ok('chart sits above the figures',g.evaluate("document.getElementById('dca-chart').getBoundingClientRect().top<document.getElementById('dca-cards').getBoundingClientRect().top")); ok('no sideways scroll (plan)',g.evaluate('document.documentElement.scrollWidth')<=w)
   if loc=='en-US': ok('no Chinese (plan)',not re.search('[\u4e00-\u9fff]',g.inner_text('.page.on')))
   g.close()
  b.close()
finally: srv.kill()
print('errs',errs)
