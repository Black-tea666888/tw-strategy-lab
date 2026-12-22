import subprocess,time,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8682'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
def ck(n,v):
    print(('ok  ' if v else 'BAD ')+n)
    if not v: errs.append(n)
U='http://localhost:8682/'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); cx=b.new_context(viewport={'width':1280,'height':900}); pg=cx.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("if(!localStorage.getItem('twlab-lang')){localStorage.setItem('twlab-lang','zh-TW')}localStorage.setItem('twlab-onboard','1')")
  pg.goto(U+'#/builder'); pg.wait_for_timeout(1500); plain=lambda:pg.inner_text('#bd-plain')
  p0=plain(); pg.fill('#nl-in','RSI 跌破 30 買進，突破 70 賣出，停損 8%'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(900); p1=plain(); ck('rule changed',p1!=p0)
  pg.click('#bd-undo'); pg.wait_for_timeout(300); ck('undo',plain()==p0); pg.click('#bd-redo'); pg.wait_for_timeout(300); ck('redo',plain()==p1)
  pg.evaluate("document.activeElement.blur()"); pg.keyboard.press('Control+z'); pg.wait_for_timeout(300); ck('ctrl z',plain()==p0); pg.keyboard.press('Control+Shift+z'); pg.wait_for_timeout(300); ck('ctrl shift z',plain()==p1)
  pg.evaluate("(()=>{const s=document.getElementById('bd-symbol');s.value='real:SIM2005';s.dispatchEvent(new Event('change'))})()"); pg.wait_for_timeout(300)
  pg.reload(); pg.wait_for_timeout(1500); ck('draft kept',plain()==p1); ck('symbol kept',pg.input_value('#bd-symbol')=='real:SIM2005')
  pg.fill('#bd-name','我的RSI'); pg.click('#bd-save'); pg.wait_for_timeout(200); pg.click('#bd-save'); L=lambda:json.loads(pg.evaluate("localStorage.getItem('twlab-builder')")); ck('save named, overwrite',len(L())==1 and L()[0]['name']=='我的RSI')
  pg.click('#bd-del'); pg.wait_for_timeout(200); ck('delete',len(L())==0); pg.click('.toast.act button'); pg.wait_for_timeout(200); ck('undo delete',len(L())==1)
  pg.click('#bt-run'); pg.wait_for_timeout(300); print(pg.inner_text('#bt-sum')); ck('map cells',pg.locator('#bt-map button').count()>20); ck('one me',pg.locator('#bt-map button.me').count()==1)
  pg.evaluate("document.getElementById('bt-out').scrollIntoView({block:'center'})"); pg.wait_for_timeout(200); pg.screenshot(path='/tmp/tune.png')
  pg.click('#bt-map button >> nth=0'); pg.wait_for_timeout(300); ck('cell applies',plain()!=p1); pg.click('#bd-undo'); pg.wait_for_timeout(300); ck('undo tune',plain()==p1)
  # calendar check: product of months = year; product of years = total
  r=pg.evaluate("""(()=>{const rows=[...document.querySelectorAll('#cal tbody tr')].map(r=>[...r.querySelectorAll('td')].map(c=>c.textContent===''?null:parseFloat(c.textContent)));let T=1,bad=0;rows.forEach(x=>{let y=1;x.slice(0,12).forEach(v=>{if(v!==null)y*=1+v/100});if(Math.abs(y-1-x[12]/100)>0.006)bad++;T*=1+x[12]/100});return [bad,(T-1)*100,document.querySelector('#bd-cards .v').textContent]})()"""); print(r); ck('months compound',r[0]==0 and abs(r[1]-float(r[2].replace('▲','').replace('▼','').replace('%','')))<0.4)
  ck('chart named','折線圖' in (pg.get_attribute('#bd-chart','aria-label') or '')); pg.focus('#bd-chart'); pg.keyboard.press('End'); pg.wait_for_timeout(100); a=pg.inner_text('#sr-live'); pg.keyboard.press('ArrowLeft'); pg.wait_for_timeout(100); bb=pg.inner_text('#sr-live'); print(a,'|',bb); ck('chart keys',a!=bb and '2026' in a)
  pg.screenshot(path='/tmp/axis.png')
  # share links
  pg.evaluate("location.hash='#/builder?s=%%%'"); pg.wait_for_timeout(300); ck('bad link safe',plain()==p1 and '損壞' in pg.inner_text('#toasts'))
  s=pg.evaluate("btoa(JSON.stringify({e:[{l:['sma',5],op:'xa',r:['sma',33]}],x:[{l:['sma',5],op:'xb',r:['sma',33]}],ej:'and',xj:'or',stop:0,tp:0,trail:0}))"); pg.evaluate("s=>location.hash='#/builder?s='+s",s); pg.wait_for_timeout(400); ck('good link in open tab','33' in plain())
  s=pg.evaluate("btoa(JSON.stringify({e:[{l:['evil',5],op:'xa',r:['sma','<img src=x>']}],x:[]}))"); q=cx.new_page(); q.route('**/gstatic.com/**',lambda r:r.abort()); q.on('pageerror',lambda e:errs.append(str(e))); q.goto(U+'#/builder?s='+s); q.wait_for_timeout(1300); ck('malformed link loads page',q.locator('#bd-entry .cond').count()>0)
  for rule in ['KD 低於 20 買進，高於 80 賣出','MACD 黃金交叉買進，死亡交叉賣出','突破 55 日新高買進，跌破 20 日新低賣出','跌破布林下軌買進，站上月線賣出']:
    pg.fill('#nl-in',rule); pg.press('#nl-in','Enter'); pg.wait_for_timeout(700); pg.click('#bt-run'); pg.wait_for_timeout(200); print(rule,'->',pg.locator('#bt-map button').count(),pg.inner_text('#bt-sum').replace('\n',' ')[:110], '| hdr',pg.inner_text('#bt-map th >> nth=0') if pg.locator('#bt-map th').count() else '')
  pg.click('#col-btn'); pg.wait_for_timeout(300)
  m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); m.route('**/gstatic.com/**',lambda r:r.abort()); m.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-theme','dark')"); m.goto(U+'#/builder'); m.wait_for_timeout(1500); m.click('#bt-run'); m.wait_for_timeout(400); ck('mobile width',m.evaluate('innerWidth')==390 and m.evaluate('document.documentElement.scrollWidth')<=390); m.wait_for_timeout(3500); m.screenshot(path='/tmp/m39.png',full_page=True)
  b.close()
finally: srv.kill()
print('errs',errs)
