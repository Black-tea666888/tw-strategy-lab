# Check page: five-sided picture agrees with the cards. Scenario page: every line drawn, a tap names the right scenario, bars add up and never mix gains with losses.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8633'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc,w in (('zh-TW',390),('en-US',360),('zh-TW',1280)):
   g=b.new_page(locale=loc,viewport={'width':w,'height':844}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.goto('http://localhost:8633/#/check'); g.wait_for_timeout(2600)
   r=g.evaluate("(()=>{const c=document.getElementById('k-radar');return [c._r.tests.filter(x=>!x.info).map(x=>Math.round(x.s)),[...document.querySelectorAll('#k-tests .test .d b')].map(x=>parseInt(x.textContent)),c._pt.every(q=>q[0]>0&&q[1]>0&&q[0]<c.clientWidth&&q[1]<c.clientHeight)]})()"); ok(f'{loc} {w}: picture and cards agree',r[0]==r[1] and len(r[0])==5 and r[2],r)
   q=g.evaluate("(()=>{const c=document.getElementById('k-radar');c.scrollIntoView({block:'center',behavior:'instant'});const b=c.getBoundingClientRect();return [b.left+c._pt[1][0],b.top+c._pt[1][1]]})()"); g.wait_for_timeout(200); q=g.evaluate("(()=>{const c=document.getElementById('k-radar'),b=c.getBoundingClientRect();return [b.left+c._pt[1][0],b.top+c._pt[1][1]]})()"); g.mouse.click(*q); g.wait_for_timeout(250); ok('corner jumps to its check',g.evaluate("[...document.querySelectorAll('#k-tests .test')].findIndex(x=>x.classList.contains('lit'))")==1)
   g.evaluate("location.hash='#/robust'"); g.wait_for_timeout(2600)
   h=g.evaluate("(()=>{const h=document.getElementById('r-hist')._h,n=+document.getElementById('r-n').value,z=h.lo<0?Math.abs(-h.lo/h.st-Math.round(-h.lo/h.st)):0,k=Math.round(-h.lo/h.st);return [h.bins.reduce((a,b)=>a+b,0),n,z,h.bins.slice(k).reduce((a,b)=>a+b,0),document.getElementById('r-money').textContent]})()")
   won=[int(x) for x in re.findall(r'\d+',h[4])[:2]]; ok('bars add up; bars right of zero equal the winners',h[0]==h[1] and h[2]<1e-6 and h[3] in won,h[:4]+[won])
   g.evaluate("document.querySelector('.page.on details.deep').open=true"); g.wait_for_timeout(300); g.evaluate("document.getElementById('r-fan').scrollIntoView({block:'center',behavior:'instant'})"); g.wait_for_timeout(300)
   v=g.evaluate("(()=>{const c=document.getElementById('r-fan'),b=c.getBoundingClientRect(),f=c._fan;return [b.left+f.X(f.S)-1,b.top+f.Y(1.15)]})()"); g.mouse.click(*v); g.wait_for_timeout(250); note=g.inner_text('#r-fan-note'); m=re.findall(r'-?\d+\.?\d*',note); row=g.evaluate("n=>{const t=document.getElementById('r-seeds');const hit=[...t.tBodies[0].rows].map(r=>[...r.cells].map(c=>c.innerText));return hit}",0)
   ok('tapped line names a real scenario',len(m)>=3 and any(m[1]+'%' == x[1].strip() and '-'+m[2]+'%' == x[3].strip() for x in row),note)
   g.mouse.click(*v); g.wait_for_timeout(200); ok('second tap clears it',g.inner_text('#r-fan-note')!=note)
   g.evaluate("document.documentElement.setAttribute('data-theme',document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark')"); g.wait_for_timeout(500); ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=w)
   if loc=='en-US': ok('no Chinese in English',not re.search('[\u4e00-\u9fff]',g.inner_text('.page.on')))
   g.close()
  g=b.new_page(locale='zh-TW',viewport={'width':390,'height':844}); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8633/#/builder'); g.wait_for_timeout(1800); g.click('#bk-run'); g.wait_for_timeout(2200); ok('builder check has the picture too',g.evaluate("(()=>{const c=document.getElementById('bk-radar');return c.clientWidth>200&&c._r.tests.length>=5})()"))
  b.close()
finally: srv.kill()
print('errs',errs)
