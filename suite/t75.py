# Paper trade buttons open the right stock with the right price everywhere, and an index offers none. Signals: the sentence on top equals the table, colours follow the buy and sell setting, counts are never shown as a gain or loss. Portfolio: one day always adds up to exactly 100%. New pictures: named and usable with the keyboard.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8635'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
num1=lambda s:float(re.sub(r'[^0-9.]','',s))
ROWS="[...document.querySelectorAll('#sg-table tbody tr')].map(r=>[r.querySelector('b').textContent,r.querySelector('.tag').classList.contains('hold'),r.querySelector('.tag.in')?'in':r.querySelector('.tag.out')?'out':''])"
def rgb(g,s): return [int(x) for x in re.findall(r'\d+',g.evaluate("s=>getComputedStyle(document.querySelector(s)).color",s))[:3]]
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w in (('zh-TW',390),('zh-CN',390),('en-US',360),('zh-TW',1280)):
   en=loc=='en-US'; g=b.new_page(locale=loc,viewport={'width':w,'height':844}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8635/#/signals'); g.wait_for_timeout(1800); seen=set(); bad=[]
   for st in ('sma','donchian','momentum'):
    g.select_option('#sg-strategy',st); g.wait_for_timeout(250)
    for a in (5,8,10,12,15,20,25,30):
      g.evaluate("a=>{const e=document.getElementById('sg-a');e.value=a;e.dispatchEvent(new Event('change'))}",a); g.wait_for_timeout(60)
      rows=g.evaluate(ROWS); say=g.inner_text('#sg-say'); top,sub=say.split('\n')[0],say.split('\n')[-1]; held=sum(r[1] for r in rows); num=sorted(int(x) for x in re.findall(r'\d+',top))
      if num!=sorted([held,len(rows)]): bad.append((st,a,top,held))
      ch=[r for r in rows if r[2]]; seen|={r[2] for r in ch}
      for kind in ('in','out'):
        q=[r[0] for r in ch if r[2]==kind]
        if any(x not in sub for x in q[:4]) or (len(q)>4 and str(len(q)-4) not in sub): bad.append((st,a,sub,q))
        if any(r[1]!=(r[2]=='in') for r in ch): bad.append('state')
      if not ch and re.search('SIM',sub): bad.append((st,a,sub))
   ok(f'{loc} {w}: sentence equals the table for 24 rules',not bad,bad[:3]); ok('entries and exits both seen',seen=={'in','out'},seen)
   ok('counts are not shown as gain or loss',g.locator('.page.on .cards .card.pos,.page.on .cards .card.neg').count()==0)
   for mode in (True,False):
      g.evaluate("m=>{document.body.classList.toggle('tw-col',m);document.getElementById('sg-say').insertAdjacentHTML('afterend','<i class=\"tag in\" id=\"zi\">x</i><i class=\"tag out\" id=\"zo\">x</i>')}",mode); i,o=rgb(g,'#zi'),rgb(g,'#zo'); ok('entry has the buy colour, exit the sell colour',(i[0]>i[1])==mode and (o[1]>o[0])==mode,(mode,i,o)); g.evaluate("['zi','zo'].forEach(x=>document.getElementById(x).remove())")
   g.evaluate("(()=>{const m=document.getElementById('sg-strategy');m.value='momentum';m.dispatchEvent(new Event('change'))})()"); g.check('#sg-changed'); g.wait_for_timeout(100)
   for a in range(20,200,5):
      g.evaluate("a=>{const e=document.getElementById('sg-a');e.value=a;e.dispatchEvent(new Event('change'))}",a)
      tx=g.inner_text('#sg-table tbody')
      if 'SIM' not in tx: ok('empty table speaks the language',bool(re.search('[\u4e00-\u9fff]',tx))!=en,tx); break
   ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=w)
   if en: ok('no Chinese',not re.search('[\u4e00-\u9fff]',g.inner_text('.page.on')))
   g.uncheck('#sg-changed'); g.wait_for_timeout(200); ok('index has no trade button, every stock has',g.locator('#sg-table button[data-pt]').count()==len(rows)-1 and g.locator('#sg-table button[data-pt=SIMIDX]').count()==0)
   def paper(tag,s):
      g.wait_for_timeout(500); h=num1(g.inner_text('#fl-px')); e=num1(g.inner_text('#pt-est tr:first-child td:last-child').split('·')[0]); c=round(g.evaluate("async s=>{const d=await (await fetch('data/prices/'+s+'.json')).json();return d.close[d.close.length-1]}",s),2); ok(tag+': stock, big price and ticket agree',g.input_value('#pt-symbol')==s and h==e==c,(s,h,e,c))
   g.evaluate("document.querySelector('#sg-table button[data-pt=SIM2005]').click()"); paper('from signals','SIM2005')
   for s,can in (('SIM2009',True),('SIMIDX',False),('SIM0050',True)):
      g.evaluate("location.hash='#/stock'"); g.wait_for_timeout(500); g.select_option('#st-symbol',s); g.wait_for_timeout(300); ok(s+' trade button',g.is_visible('#st-go-pt')==can and g.locator('.stact .row >> nth=0').locator('button.primary:visible').count()==1)
      if can: g.click('#st-go-pt'); paper('from the stock page',s)
   g.evaluate("location.hash='#/portfolio'"); g.wait_for_timeout(1300); g.focus('#p-flow'); off=[]; notes=set()
   for i in range(45):
      g.keyboard.press('Shift+ArrowRight' if i<38 else 'ArrowLeft'); n=g.inner_text('#p-flow-note'); notes.add(n); pc=[int(x) for x in re.findall(r'(\d+)%',n)]
      if sum(pc)!=100: off.append(n)
   ok('every day adds up to exactly 100%',not off and len(notes)>38,(len(notes),off[:2])); ok('picture is read out',g.inner_text('#p-flow-note') in g.get_attribute('#p-flow','aria-label'))
   g.keyboard.press('Escape'); ok('Escape shows the whole picture again',not re.search(r'\d%',g.inner_text('#p-flow-note')))
   g.evaluate("location.hash='#/compare'"); g.wait_for_timeout(1000); m=g.get_attribute('#c-map','aria-label'); tb=g.evaluate("[...document.querySelectorAll('#c-table tbody tr')].map(r=>[r.cells[0].innerText.trim(),r.cells[2].innerText.trim(),r.cells[3].innerText.trim()])"); ok('map read out equals the table',all(x in m for r in tb for x in r),m)
   g.evaluate("location.hash='#/robust'"); g.wait_for_timeout(1800); 
   if not g.get_attribute('#r-fan','aria-label'): g.click('#r-run'); g.wait_for_timeout(1500)
   g.focus('#r-fan'); g.keyboard.press('ArrowRight'); g.keyboard.press('ArrowRight'); n=g.inner_text('#r-fan-note'); ok('arrows pick a scenario',re.search(r'\b2\b|第 2 ',n) and n in g.get_attribute('#r-fan','aria-label'),n); g.keyboard.press('Escape'); ok('Escape clears it',g.inner_text('#r-fan-note')!=n)
   g.close()
  b.close()
finally: srv.kill()
print('errs',errs)
