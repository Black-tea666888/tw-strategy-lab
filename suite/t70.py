# Looks: every page has its own title picture that never covers text; stock chart on the first screen, candles when there is room; market table shows trend and today's change on a phone.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8631'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
P=['builder','check','markets','dca','learn','analyze','paper','signals','sizer','alerts','challenge','strategy','portfolio','optimize','compare','robust']
J="""h=>{const s=document.querySelector('.page.on'),c=s.querySelector('canvas.pgart');if(!c)return null;const r=c.getBoundingClientRect(),d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=16)if(d[i])n++;const hit=[];
 [...s.children].slice(1,6).forEach(e=>{const w=document.createTreeWalker(e,NodeFilter.SHOW_TEXT);let t;while(t=w.nextNode()){if(!t.textContent.trim())continue;const g=document.createRange();g.selectNodeContents(t);for(const q of g.getClientRects())if(q.width&&q.right>r.left+r.width*.12&&q.left<r.right&&q.bottom>r.top+6&&q.top<r.bottom-6)hit.push(t.textContent.trim().slice(0,30))}});return {n,hit}}"""
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w,h0,th in (('zh-TW',390,844,'dark'),('en-US',360,780,'dark'),('zh-TW',1280,850,'light'),('en-US',820,1100,'light')):
   c=b.new_context(locale=loc,viewport={'width':w,'height':h0}); g=c.new_page(); g.add_init_script(f"localStorage.setItem('twlab-theme','{th}')"); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8631/#/home'); g.wait_for_timeout(1500); bad=[]
   for h in P:
      g.evaluate("h=>location.hash='#/'+h",h); g.wait_for_timeout(1250); r=g.evaluate(J,h)
      if not r or r['n']<60 or r['hit'] or g.evaluate('document.documentElement.scrollWidth')>w: bad.append((h,r))
   ok(f'{loc} {w}: 16 title pictures, no text covered',not bad,bad or '')
   if w<=390:
      g.evaluate("location.hash='#/stock'"); g.wait_for_timeout(700); r=g.locator('#st-chart').bounding_box(); ok('stock chart is on the first screen',r['y']+r['height']<h0,round(r['y']+r['height']))
      g.evaluate("location.hash='#/markets'"); g.wait_for_timeout(700); q=g.evaluate("(()=>{const t=document.querySelector('#m-table tbody tr'),b=document.querySelector('#m-table').closest('.tablewrap').getBoundingClientRect(),i=[...t.cells].findIndex(c=>/%/.test(c.innerText)),r=t.cells[i].getBoundingClientRect(),s=t.querySelector('canvas.spark').getBoundingClientRect();return [r.right<=b.right+1,s.width>40]})()"); ok('trend and today\'s change both visible',all(q),q)
   c.close()
  g=b.new_page(locale='zh-TW',viewport={'width':390,'height':844}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.goto('http://localhost:8631/#/stock'); g.wait_for_timeout(1500)
  g.evaluate("['st-ma20','st-ma60'].forEach(i=>{const e=document.getElementById(i);if(e.checked)e.click()})")
  COL="""()=>{const c=document.getElementById('st-chart'),g=c._g,k=c.width/c.clientWidth,d=c.getContext('2d').getImageData(g.L*k,g.T*k,(g.R-g.L)*k,(g.B-g.T)*.8*k).data;let r=0,q=0;for(let i=0;i<d.length;i+=4)if(d[i+3]>200){if(d[i]>190&&d[i+1]<110)r++;else if(d[i+1]>120&&d[i]<90)q++}return [r,q]}"""
  one=g.evaluate(COL); g.click('#st-range [data-r="63"]'); g.wait_for_timeout(300); two=g.evaluate(COL); ok('a year is one coloured line, three months are red and green candles',min(one)<40 and min(two)>150,(one,two))
  want=g.evaluate("fetch('data/index.json').then(r=>r.json()).then(i=>fetch(i.symbols[0].file)).then(r=>r.json()).then(d=>{const n=d.close.length;return [Math.max(...d.high.slice(n-63)),Math.min(...d.low.slice(n-63))]})"); y=g.evaluate("v=>{const q=document.getElementById('st-chart')._g;return v.map(q.Y).concat(q.T,q.B)}",want); ok('no candle leaves the chart',y[0]>=y[2]-1 and y[1]<=y[3]+1,[round(t) for t in y])
  b.close()
finally: srv.kill()
print('errs',errs)
