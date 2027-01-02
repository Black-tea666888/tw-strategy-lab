# AI lives in the dock on phones and covers nothing; header is one row; builder settings fold; alert picture and size bars tell the truth; simplified names.
import os; os.environ['TSL_FOLDED']='1'
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8644'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
num=lambda s:float(re.sub(r'[^0-9.\-]','',s))
PAGES=['home','builder','check','markets','stock','analyze','paper','signals','alerts','sizer','challenge','dca','learn','strategy','portfolio','optimize','compare','robust','methods']
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w in (('zh-TW',390),('en-US',360),('zh-CN',360),('zh-TW',820)):
   c=b.new_context(locale=loc,viewport={'width':w,'height':844},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8644/#/home'); g.wait_for_timeout(1400); bad=[]
   go=lambda h,ms=700:(g.evaluate("h=>location.hash='#/'+h",h),g.wait_for_timeout(ms))
   for h in PAGES:
      go(h); r=g.evaluate("(()=>{const f=document.getElementById('ai-fab'),b=document.getElementById('tabbar'),q=f.getBoundingClientRect(),z=b.getBoundingClientRect(),hd=document.querySelector('header.top').getBoundingClientRect();return [b.contains(f),q.left>=z.left&&q.right<=z.right&&q.top>=z.top&&q.bottom<=z.bottom,q.width>=44&&q.height>=44,hd.height<=62,document.documentElement.scrollWidth<=innerWidth,document.querySelector('.page.on').innerText]})()")
      if not all(r[:5]) or (loc=='en-US' and re.search('[\u4e00-\u9fff]',r[5])) or (loc=='zh-CN' and re.search('[擬權數導體電設計運鋼鐵]',r[5])): bad.append((h,r[:5],re.findall('.{0,8}[擬權數導體電設計運鋼鐵].{0,8}',r[5])[:3] if loc=='zh-CN' else ''))
   ok(f'{loc} {w}: {len(PAGES)} pages, AI in the dock, header one row, right language',not bad,bad or '')
   g.tap('#ai-fab'); g.wait_for_timeout(400); ok('AI opens',g.is_visible('#ai-panel')); g.tap('#ai-fab') if not g.is_visible('#ai-x') else g.tap('#ai-x'); g.wait_for_timeout(300); ok('and closes',not g.is_visible('#ai-panel'))
   # builder
   go('builder',1500); ok('builder settings folded, rule readable',not g.is_visible('#setbox-builder') and len(g.inner_text('#set-builder em'))>12,g.inner_text('#set-builder em')[:60]); before=g.inner_text('#set-builder em')
   g.fill('#nl-in','Buy when RSI falls below 30, sell above 70' if loc=='en-US' else 'RSI 跌破 30 買進，突破 70 賣出'); g.keyboard.press('Enter'); g.wait_for_timeout(1300); ok('a typed rule shows up in the line','RSI' in g.inner_text('#set-builder em') and g.inner_text('#set-builder em')!=before)
   m=g.inner_text('#bd-cards .card .v'); g.tap('#set-builder'); g.evaluate("(()=>{const s=document.getElementById('bd-symbol');s.selectedIndex=3;s.dispatchEvent(new Event('change',{bubbles:true}))})()"); g.wait_for_timeout(400); g.locator('#setbox-builder .setdone').tap(); g.wait_for_timeout(1300); ok('another stock gives another result',g.inner_text('#bd-cards .card .v')!=m and not g.is_visible('#setbox-builder'))
   # alerts: picture recomputed from the price file
   go('alerts'); sym=g.evaluate("document.getElementById('al-symbol').value"); D=g.evaluate("s=>fetch('data/prices/'+s+'.json').then(r=>r.json())",sym); C=D['close']; n=len(C); a=max(1,n-250); px=C[-1]
   for ty,v in (('above',round(px*1.05,1)),('below',round(px*1.02,1)),('up',2),('down',3),('above',px*50)):
      g.evaluate("t=>{const s=document.getElementById('al-type');s.value=t;s.dispatchEvent(new Event('change',{bubbles:true}))}",ty); g.fill('#al-val',str(v)); g.wait_for_timeout(120)
      f={'above':lambda i:C[i]>v>=C[i-1],'below':lambda i:C[i]<v<=C[i-1],'up':lambda i:(C[i]/C[i-1]-1)*100>=v,'down':lambda i:-(C[i]/C[i-1]-1)*100>=v}[ty]; want=[i for i in range(a,n) if f(i)]; got=g.evaluate("document.getElementById('al-pic')._hits"); say=g.inner_text('#al-say'); ok(f'{ty} {v}: {len(want)} times',got==want and (not want or D['dates'][want[-1]] in say),say[:70])
   g.evaluate("(()=>{const s=document.getElementById('al-type');s.value='above';s.dispatchEvent(new Event('change',{bubbles:true}));document.activeElement.blur();document.getElementById('al-pic').scrollIntoView({block:'center',behavior:'instant'})})()"); g.wait_for_timeout(900); g.locator('#al-pic').tap(position={'x':150,'y':60}); v=float(g.input_value('#al-val')); ok('tapping the chart sets a price',min(C[a:])*.9<v<max(C[a:])*1.1,v)
   g.evaluate("document.getElementById('al-add').click()"); g.wait_for_timeout(200); ok('alert created at that price',g.evaluate("JSON.parse(localStorage.getItem('twlab-alerts')).list.slice(-1)[0].val")==v)
   # size
   go('sizer'); S=lambda i:g.evaluate("i=>{const e=document.getElementById('sz-bars').children[i];return [e.querySelector('b').textContent,parseFloat(e.querySelector('i').style.width)]}",i)
   for acct,risk,en,st in ((1000000,1,100,95),(300000,2,50,46),(5000000,.5,820,800)):
      for k,x in (('acct',acct),('risk',risk),('entry',en),('stop',st)): g.fill('#sz-'+k,str(x))
      g.wait_for_timeout(900); loss=-num(g.evaluate("document.querySelectorAll('#sz-cards .card')[2].querySelector('.v').innerText")); q=S(1); z=S(2); ok(f'size bars {acct}',abs(num(q[0].split('/')[0])-loss)<=1 and abs(q[1]-loss/(acct*risk/100)*100)<.2 and abs(num(z[0].split('(')[0])-(acct-10*loss))<=10,(q,z))
   g.fill('#sz-stop','2000'); g.wait_for_timeout(200); ok('no bars for a wrong stop',g.evaluate("document.getElementById('sz-bars').children.length")==0); c.close()
  g=b.new_page(locale='zh-TW',viewport={'width':1280,'height':850}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.goto('http://localhost:8644/#/builder'); g.wait_for_timeout(1500); ok('desktop keeps the floating AI button',not g.evaluate("document.getElementById('tabbar').contains(document.getElementById('ai-fab'))") and g.is_visible('#ai-fab') and g.is_visible('#setbox-builder')); g.set_viewport_size({'width':700,'height':850}); g.wait_for_timeout(300); ok('moves into the dock when narrow',g.evaluate("document.getElementById('tabbar').contains(document.getElementById('ai-fab'))")); g.set_viewport_size({'width':1280,'height':850}); g.wait_for_timeout(300); ok('and back',not g.evaluate("document.getElementById('tabbar').contains(document.getElementById('ai-fab'))"))
  b.close()
finally: srv.kill()
print('errs',errs)
