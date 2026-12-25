# Simulated trading session: matching engine checked on its own (fl_node.js), then the screen: open, order, wait, cancel, reload, leave, next day, reset.
import subprocess,time,re,json,os
from playwright.sync_api import sync_playwright
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
r=subprocess.run(['node','/tmp/fl_node.js'],cwd='/home/claude/tw-strategy-lab',capture_output=True,text=True); ok('matching engine',r.returncode==0,r.stdout.strip().split('\n')[-1])
srv=subprocess.Popen(['python3','-m','http.server','8629'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
  g.goto('http://localhost:8629/#/paper'); g.wait_for_timeout(1800); st=lambda:json.loads(g.evaluate("localStorage.getItem('twlab-paper-v2')")); tx=lambda q:g.inner_text(q); clk=lambda:tx('#fl-clock')
  ok('starts closed, with an invitation to open',tx('#fl-go')=='開盤' and g.is_visible('.fl-hint') and not g.is_visible('#fl-book')); g.tap('#fl-go'); g.wait_for_timeout(1500); a=tx('#fl-px'); k=clk(); g.wait_for_timeout(2500)
  ok('the clock runs',clk()!=k,(k,clk())); ok('says it is simulated','模擬行情，不是真實股價' in tx('#fl')); g.tap('#fl-go'); g.wait_for_timeout(300); k=clk(); a=tx('#fl-px'); g.wait_for_timeout(1200); ok('pause stops everything',clk()==k and tx('#fl-px')==a and tx('#fl-go')=='繼續')
  bids=[float(x) for x in g.eval_on_selector_all('#fl-book .r button:nth-child(2)','e=>e.map(x=>x.textContent)')]; asks=[float(x) for x in g.eval_on_selector_all('#fl-book .r button:nth-child(3)','e=>e.map(x=>x.textContent)')]; ok('five bids below five offers',bids==sorted(bids,reverse=True) and asks==sorted(asks) and bids[0]<asks[0],(bids[0],asks[0])); ok('last price is the bid or the offer',float(a) in (bids[0],asks[0]))
  g.tap('#fl-q .b1'); g.wait_for_timeout(700); g.tap('#pt-submit'); g.tap('#pt-ok'); g.wait_for_timeout(300); f=st()['fills'][0]; ok('a market buy fills at the best offer',f['px']==asks[0] and f['qty']==1000 and 'tm' in f,f['px'])
  g.locator('#fl-book .r:nth-child(5) button:nth-child(2)').tap(); g.wait_for_timeout(200); ok('tapping a price fills in the limit',float(g.input_value('#pt-lmt'))==bids[4] and g.input_value('#pt-type')=='lmt'); g.tap('#pt-submit'); g.tap('#pt-ok'); g.wait_for_timeout(300); s=st(); ok('a lower bid waits',len(s['open'])==1 and s['open'][0]['lmt']==bids[4] and g.is_visible('#pt-open')); ok('and is marked in the book',g.locator('#fl-book button.own').count()==1); g.locator('#pt-open button[data-cancel]').tap(); g.wait_for_timeout(200); ok('cancel works',st()['open']==[])
  for v,w in (('1','之間'),('99999','之間')): g.fill('#pt-lmt',v); g.tap('#pt-submit'); ok('limit '+v+' refused',w in tx('#pt-msg') and not g.is_visible('#pt-ok'))
  g.wait_for_timeout(600); g.fill('#pt-lmt',str(round(bids[1]+.13,2))); g.tap('#pt-submit'); ok('off-step price is corrected',(g.wait_for_timeout(300),1)[1] and float(g.input_value('#pt-lmt'))==bids[1] and '已調整' in tx('#pt-msg'),(bids[1],g.input_value('#pt-lmt'),tx('#pt-msg'))); g.tap('#pt-cancel')
  s0=st(); k=clk(); a=tx('#fl-px'); g.reload(); g.wait_for_timeout(1800); ok('reload keeps the day, the price and the account',tx('#fl-px')==a and clk()==k and st()['cash']==s0['cash'],(a,tx('#fl-px'),clk()))
  g.tap('#fl-go'); g.wait_for_timeout(600); g.evaluate("location.hash='#/home'"); g.wait_for_timeout(400); k=st()['floor']['step']; g.wait_for_timeout(1500); ok('leaving the page pauses',st()['floor']['step']==k); g.evaluate("location.hash='#/paper'"); g.wait_for_timeout(1500); ok('coming back goes on',tx('#fl-go')=='暫停')
  g.evaluate("document.querySelector('#fl-speed [data-s=\"300\"]').click()"); g.evaluate("document.querySelector('#pt-side [data-v=buy]').click()"); g.select_option('#pt-type','lmt'); lo=float(re.search(r'跌停 ([\d.]+)',tx('#fl-ohl')).group(1)); g.fill('#pt-lmt',str(lo)); g.tap('#pt-submit'); g.tap('#pt-ok'); g.wait_for_timeout(300); ok('order at the lower limit waits',len(st()['open'])==1)
  x0=g.locator('#pt-pos tbody tr').first.locator('td').nth(3).inner_text(); g.evaluate("window.__b=document.querySelector('#pt-pos button[data-close]')"); g.wait_for_timeout(3000); ok('holdings move with the market, buttons stay put',g.evaluate("window.__b.isConnected") and g.locator('#pt-pos tbody tr').first.locator('td').nth(3).inner_text()==tx('#fl-px') or x0!=g.locator('#pt-pos tbody tr').first.locator('td').nth(3).inner_text())
  for _ in range(90):
      if tx('#fl-go')=='下一個交易日': break
      g.wait_for_timeout(1000)
  s=st(); ok('the day ends at 13:30 and unfilled orders are cancelled','13:30' in clk() and s['open']==[] and s['floor']['step']==3240,clk()); cl=float(tx('#fl-px')); eq=round(s['cash']['TWD']+cl*1000); ok('equity = cash + holdings',f'{eq:,}' in tx('#pt-cards'),eq)
  g.evaluate("document.querySelector('#pt-side [data-v=sell]').click()"); g.select_option('#pt-type','mkt'); g.fill('#pt-qty','1000'); g.tap('#pt-submit'); g.tap('#pt-ok'); g.wait_for_timeout(300); ok('an order after the close is kept for the opening',len(st()['open'])==1); d0=s['floor']['date']; g.tap('#fl-go'); g.wait_for_timeout(900); s=st(); op=float(re.search(r'開盤 ([\d.]+)',tx('#fl-ohl')).group(1)); ok('and fills at the opening price of the next day',s['open']==[] and s['fills'][0]['side']=='sell' and s['fills'][0]['px']==op and s['floor']['day']==2 and s['floor']['date']>d0,(op,s['floor']['date'])); ok('yesterday close is the new reference',s['floor']['ref']['SIM2001']==cl)
  ok('no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=390); g.evaluate("document.getElementById('pt-reset').click()"); g.wait_for_timeout(400); ok('reset goes back to the start',tx('#fl-go')=='開盤' and 'floor' not in st() and st()['cash']['TWD']==5000000)
  e=b.new_page(locale='en-US',viewport={'width':1280,'height':900}); e.route('**/gstatic.com/**',lambda r:r.abort()); e.on('pageerror',lambda x:errs.append(str(x))); e.goto('http://localhost:8629/#/paper'); e.wait_for_timeout(1500); e.click('#fl-go'); e.wait_for_timeout(1500); t=re.sub(r'SIM\d+ [^\n]*','',e.inner_text('.page.on')); ok('English only',not re.search('[\u4e00-\u9fff]',t),re.findall('[\u4e00-\u9fff]+',t)[:4])
  b.close()
finally: srv.kill()
print('errs',errs)
