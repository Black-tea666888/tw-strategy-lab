# Portfolio: what each stock added, minus costs, equals the result; the split never passes 100% or the cap. Compare: race order equals the table, race can be skipped, follows a finger; names on the map never overlap.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8634'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
num=lambda s:float(re.sub(r'[^0-9.\-]','',s))
EARN="[...document.querySelectorAll('#p-earn button')].map(b=>[b.querySelector('.n').innerText.trim(),b.querySelector('.v').innerText])"
RACE="(()=>{const y=e=>+(/translateY\\(([\\d.]+)px/.exec(e.style.transform)||[0,0])[1];return [...document.querySelectorAll('#c-race>div')].sort((a,b)=>y(a)-y(b)).map(e=>[e.querySelector('.n').innerText,e.querySelector('.v').innerText])})()"
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w in (('zh-TW',390),('en-US',360),('zh-TW',1280)):
   g=b.new_page(locale=loc,viewport={'width':w,'height':900}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8634/#/portfolio'); g.wait_for_timeout(1800)
   def bal(tag,cost=True):
      r=g.evaluate(EARN); parts=[num(x[1]) for x in r[:-1]]; tot=num(r[-1][1]); card=num(g.inner_text('#p-cards .card .v'))*1000
      ok(tag+': parts add up to the result',abs(sum(parts)-tot)<=len(parts) and abs(tot-card)<=6,(round(sum(parts)),tot,round(card)))
   bal(f'{loc} {w}')
   g.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); g.wait_for_timeout(200)
   for sel,val in (('#p-weight','invvol'),('#p-rebal','0'),('#p-strategy','momentum')): g.select_option(sel,val); g.wait_for_timeout(1100); bal(val)
   g.uncheck('#p-costs'); g.wait_for_timeout(1100); bal('no costs'); ok('no cost row without costs',len(g.evaluate(EARN))==9); g.check('#p-costs')
   g.uncheck('#p-sym-1'); g.wait_for_timeout(1100); bal('seven stocks'); g.select_option('#p-rebal','21'); g.wait_for_timeout(200)
   g.evaluate("document.getElementById('p-flow').scrollIntoView({block:'center',behavior:'instant'})"); g.wait_for_timeout(250); q=g.locator('#p-flow').bounding_box(); g.mouse.move(q['x']+q['width']*.6,q['y']+80); g.wait_for_timeout(150); note=g.inner_text('#p-flow-note'); pc=[int(x) for x in re.findall(r'(\d+)%',note)]; ok('one day adds up to 100%, nobody far above the cap',abs(sum(pc)-100)<=4 and max(pc[:-1] or [0])<45,note)
   g.locator('#p-earn button').nth(0).click(); g.wait_for_timeout(100); ok('tapping a stock marks it',g.get_attribute('#p-earn button >> nth=0','aria-pressed')=='true')
   ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=w)
   if loc=='en-US': ok('no Chinese',not re.search('[\u4e00-\u9fff]',g.inner_text('.page.on')))
   g.evaluate("location.hash='#/compare'"); g.wait_for_timeout(1200)
   def table(): return sorted([(num(r[2]),r[0]) for r in g.evaluate("[...document.querySelectorAll('#c-table tbody tr')].map(r=>[...r.cells].map(c=>c.innerText.trim()))")],reverse=True)
   r=g.evaluate(RACE); tb=table(); ok('final order equals the table',[num(x[1]) for x in r]==[x[0] for x in tb] and [x[0] for x in r]==[x[1] for x in tb],r)
   g.click('#c-play'); g.wait_for_timeout(900); mid=g.evaluate(RACE); d=g.inner_text('#c-day'); vs=[num(x[1]) for x in mid]; ok('race runs in order',vs==sorted(vs,reverse=True) and mid!=r and num(d)<749,(d,vs)); g.click('#c-play'); g.wait_for_timeout(150); ok('skip shows the end',g.evaluate(RACE)==r)
   g.click('#c-play'); g.evaluate("location.hash='#/home'"); g.wait_for_timeout(500); g.evaluate("location.hash='#/compare'"); g.wait_for_timeout(600); ok('leaving stops the race',g.evaluate(RACE)==r)
   g.evaluate("document.getElementById('c-chart').scrollIntoView({block:'center',behavior:'instant'})"); g.wait_for_timeout(250); q=g.locator('#c-chart').bounding_box(); g.mouse.move(q['x']+q['width']*.5,q['y']+90); g.mouse.move(q['x']+q['width']*.5+3,q['y']+90); g.wait_for_timeout(200); d=g.inner_text('#c-day'); g.mouse.move(2,2); g.wait_for_timeout(300); ok('bars follow the finger and come back',250<num(d)<500 and g.evaluate(RACE)==r,d)
   bad=[]
   for v in g.evaluate("[...document.getElementById('c-symbol').options].map(o=>o.value)")[:14]:
      g.select_option('#c-symbol',v); g.wait_for_timeout(120)
      if g.evaluate("(()=>{const u=document.getElementById('c-map')._u.slice(4);return u.some((a,i)=>u.some((b,j)=>j>i&&a[0]<b[0]+b[2]&&a[0]+a[2]>b[0]&&a[1]<b[1]+b[3]&&a[1]+a[3]>b[1]))})()"): bad.append(v)
      if [x[0] for x in table()]!=[num(x[1]) for x in g.evaluate(RACE)]: bad.append(('order',v))
   ok('14 markets: names never overlap, order right',not bad,bad)
   ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=w); g.close()
  b.close()
finally: srv.kill()
print('errs',errs)
