import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8684'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
def ck(n,v):
    print(('ok  ' if v else 'BAD ')+n); 
    if not v: errs.append(n)
CASES={'RSI 14 低於 30 買進，高於 70 賣出':['30','70','14'],'KD在20以下黃金交叉買進，80以上死亡交叉賣出':['20','80'],'20MA大於60MA買進，20MA小於60MA賣出':['20','60'],'跌破月線或虧損7.5%賣出，站上月線買進':['7.5%','20']}
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.route('**/workers.dev/**',lambda r:r.fulfill(status=500,body='x'))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')")
  pg.goto('http://localhost:8684/#/builder'); pg.wait_for_timeout(1500)
  for s,w in CASES.items():
    pg.fill('#nl-in',s); pg.press('#nl-in','Enter'); pg.wait_for_timeout(500); x=pg.inner_text('#bd-plain'); print(x); ck(s,all(k in x for k in w) and 'ok' in pg.get_attribute('#nl-msg','class'))
  pg.fill('#nl-in','外資連買三天且站上月線買進，均線糾結賣出'); pg.wait_for_timeout(500); ck('live warns','外資' in pg.inner_text('#nl-live .nl-skip')); pg.screenshot(path='/tmp/warn.png'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(500); print(pg.inner_text('#nl-msg')); ck('build warns','warn' in pg.get_attribute('#nl-msg','class'))
  pg.fill('#nl-in','不要在月線之下買進'); pg.wait_for_timeout(500); ck('negation live','不要' in pg.inner_text('#nl-live')); pg.press('#nl-in','Enter'); pg.wait_for_timeout(700); print(pg.inner_text('#nl-msg')); ck('negation refused','bad' in pg.get_attribute('#nl-msg','class'))
  pg.fill('#nl-in','月線站上季線買進，死亡交叉賣出，停利 10%'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(500); ck('take-profit translated','take' not in pg.inner_text('#bd-ins') and '停利' in pg.inner_text('#bd-ins'))
  a=pg.inner_text('#bd-trades tbody tr >> nth=0'); pg.evaluate("(()=>{const s=document.getElementById('bd-fill');s.value='open';s.dispatchEvent(new Event('change'))})()"); pg.wait_for_timeout(400); c=pg.inner_text('#bd-trades tbody tr >> nth=0'); print(a.replace('\t',' '),'|',c.replace('\t',' ')); ck('fill changes trades',a!=c and '隔天開盤' in pg.inner_text('#bd-plain'))
  pg.reload(); pg.wait_for_timeout(1500); ck('fill kept',pg.input_value('#bd-fill')=='open'); pg.click('#bt-run'); pg.click('#bk-run'); pg.click('#bs-run'); pg.wait_for_timeout(1500); ck('tools run',pg.locator('#bt-map button').count()>10 and pg.locator('#bk-tests .test').count()>=5 and pg.locator('#bs-table tbody tr').count()>10)
  pg.click('#bt-map button >> nth=0'); pg.wait_for_timeout(300); ck('fill survives tuning',pg.input_value('#bd-fill')=='open')
  b.close()
finally: srv.kill()
print('errs',errs)
