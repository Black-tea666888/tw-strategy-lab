import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8686'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
def ck(n,v):
    print(('ok  ' if v else 'BAD ')+n)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':1100}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')")
  pg.goto('http://localhost:8686/#/builder'); pg.wait_for_timeout(1500)
  def go(s): pg.fill('#nl-in',s); pg.wait_for_timeout(350); lv=pg.inner_text('#nl-live').replace('\n',' '); pg.press('#nl-in','Enter'); pg.wait_for_timeout(500); return lv,pg.inner_text('#bd-plain'),pg.inner_text('#nl-msg')
  a=go('連續三天下跌買進，持有10天賣出'); print(a); ck('streak+hold','小於等於 -3' in a[1] and '10 個交易日' in a[1] and '沒有用到' not in a[2]); ck('time exits labelled','持有期滿' in pg.inner_text('#bd-trades'))
  d=pg.evaluate("[...document.querySelectorAll('#bd-trades tbody tr')].map(r=>r.children[2].textContent)"); ck('10 day trades',all(x=='10' for x in d[1:-1]))
  pg.evaluate("document.querySelector('#bd-hold').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/hold.png')
  pg.click('#bk-run'); pg.click('#bt-run'); pg.click('#bs-run'); pg.wait_for_timeout(1300); ck('tools without sell rule',pg.locator('#bk-tests .test').count()>=5 and pg.locator('#bs-table tbody tr').count()>10)
  pg.reload(); pg.wait_for_timeout(1500); ck('hold kept',pg.input_value('#bd-hold')=='10' and '10 個交易日' in pg.inner_text('#bd-plain'))
  a=go('股價低於季線10%買進，漲10%賣出，跌5%賣出'); print(a[1]); ck('bias','-10' in a[1] and '停利 10%' in a[1] and '停損 5%' in a[1])
  # signals page respects stops: compare with last trade state on every market
  pg.click('#bd-to-sg'); pg.wait_for_timeout(700); st=pg.evaluate("[...document.querySelectorAll('#sg-table tbody tr')].map(r=>[r.querySelector('b').textContent,r.querySelector('.tag').classList.contains('hold')])")
  pg.evaluate("location.hash='#/builder'"); pg.wait_for_timeout(400); bad=[]
  for s,on in st:
    pg.evaluate("s=>{const e=document.getElementById('bd-symbol');e.value='real:'+s;e.dispatchEvent(new Event('change'))}",s); pg.wait_for_timeout(60); o='持倉中' in pg.inner_text('#bd-trades')
    if o!=on: bad.append((s,on,o))
  print(len(st),'markets, state mismatches',bad); ck('signals match backtest',not bad)
  # remove all sell conditions and exits -> clear message
  pg.evaluate("['bd-stop','bd-tp','bd-trail','bd-hold'].forEach(i=>{const e=document.getElementById(i);e.value=0;e.dispatchEvent(new Event('input'))})"); pg.click('#bd-run'); pg.wait_for_timeout(200); ck('no way out explained','賣出方式' in pg.inner_text('#bd-msg'))
  for h in ['portfolio','paper','dca','alerts']: pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(500)
  m=b.new_page(viewport={'width':360,'height':800},is_mobile=True,has_touch=True); m.route('**/gstatic.com/**',lambda r:r.abort()); m.add_init_script("localStorage.setItem('twlab-lang','zh-TW')"); m.goto('http://localhost:8686/#/builder'); m.wait_for_timeout(1300); m.fill('#nl-in','連續三天下跌買進，持有10天賣出'); m.press('#nl-in','Enter'); m.wait_for_timeout(600); ck('mobile fits',m.evaluate('innerWidth')==360)
  b.close()
finally: srv.kill()
print('errs',errs)
