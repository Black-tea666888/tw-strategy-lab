# Taiwan ETFs pay 0.1% sell tax and stocks 0.3% in every backtest, by whatever route the symbol is chosen. Results are re-calculated here from the price file.
import subprocess,time,json
from playwright.sync_api import sync_playwright
R='/home/claude/tw-strategy-lab'
srv=subprocess.Popen(['python3','-m','http.server','8625'],cwd=R,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
D={s:json.load(open(f'{R}/data/prices/{s}.json')) for s in ('SIM0050','SIM2001')}
BUY=.001425+.0005
def total(d,trades,tax):  # trades: (entry index, exit index or None), filled at those closes
    p=d['close'];v=1.
    for a,b in trades:
        for t in range(a+1,(len(p)-1 if b is None else b)+1): v*=p[t]/p[t-1]-(BUY if t==a+1 else 0)
        if b is not None and b<len(p)-1: v*=1-BUY-tax
    return f'{(v-1)*100:.2f}%'
def sma(p,a=20,b=60):
    L=[];e=None
    for t in range(b-1,len(p)):
        up=sum(p[t-a+1:t+1])/a>sum(p[t-b+1:t+1])/b
        if up and e is None: e=t
        if not up and e is not None: L.append((e,t)); e=None
    return L+([(e,None)] if e is not None else [])
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(locale='en-US',viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.goto('http://localhost:8625/#/strategy'); pg.wait_for_timeout(1800); card=lambda s:(pg.wait_for_timeout(1300),pg.inner_text(s).replace('\n',' '))[1]  # figures count up first
  for s,tax in (('SIM2001',.003),('SIM0050',.001),('SIM2001',.003)):
    pg.select_option('#s-symbol','real:'+s); pg.wait_for_timeout(500); w=total(D[s],sma(D[s]['close']),tax); c=card('#s-cards'); ok('workbench '+s,w in c,(w,c[:60])); ok(' tax box',pg.input_value('#s-tax')==f'{tax*100:.1f}',pg.input_value('#s-tax'))
  # a rate typed by the user stays when the symbol changes
  pg.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); pg.fill('#s-tax','0.2'); pg.select_option('#s-symbol','real:SIM0050'); pg.wait_for_timeout(400); ok('typed rate kept',pg.input_value('#s-tax')=='0.2')
  # ... also 0.3 typed on purpose for the ETF on screen
  pg.fill('#s-tax','0.3'); pg.wait_for_timeout(500); ok('typed 0.3 kept',pg.input_value('#s-tax')=='0.3' and total(D['SIM0050'],sma(D['SIM0050']['close']),.003) in card('#s-cards'))
  # from the stock page into the workbench (the symbol is set by the page, not by hand)
  pg.reload(); pg.wait_for_timeout(1500); pg.goto('http://localhost:8625/#/stock'); pg.wait_for_timeout(700); pg.select_option('#st-symbol','SIM0050'); pg.wait_for_timeout(300); pg.evaluate("document.getElementById('st-go-bt').click()"); pg.wait_for_timeout(700)
  ok('opened from the stock page',pg.input_value('#s-symbol')=='real:SIM0050' and pg.input_value('#s-tax')=='0.1' and total(D['SIM0050'],sma(D['SIM0050']['close']),.001) in card('#s-cards'),pg.input_value('#s-tax'))
  for h,k in (('optimize','o'),('compare','c')):
    pg.goto('http://localhost:8625/#/'+h); pg.wait_for_timeout(700)
    for s,v in (('SIM0050','0.1'),('SIM2001','0.3')): pg.select_option(f'#{k}-symbol','real:'+s); pg.wait_for_timeout(500); ok(f'{h} {s}',pg.input_value(f'#{k}-tax')==v)
  # builder: rebuild the return from its own list of trades
  pg.goto('http://localhost:8625/#/builder'); pg.wait_for_timeout(800); pg.fill('#nl-in','Buy when RSI falls below 45, sell when RSI rises above 60'); pg.press('#nl-in','Enter'); pg.wait_for_timeout(600)
  for s,tax in (('SIM0050',.001),('SIM2001',.003)):
    pg.select_option('#bd-symbol','real:'+s); pg.wait_for_timeout(800); pg.evaluate("document.getElementById('bd-run')&&document.getElementById('bd-run').click()"); pg.wait_for_timeout(500)
    T=pg.evaluate("[...document.querySelectorAll('#bd-trades tbody tr')].map(r=>[...r.cells].map(c=>c.textContent))"); ds=D[s]['dates']; n=len(ds)
    L=sorted((ds.index(r[0]),ds.index(r[1])) for r in T if r[0] in ds); w=total(D[s],L,tax); other=total(D[s],L,.004-tax); c=card('#bd-cards'); ok('builder '+s,len(L)>2 and w!=other and w in c,(len(L),w,other,c[:60]))
  # an imported ETF: symbol code at the start of the name
  open('/tmp/etf63.csv','w').write('Date,Close\n'+'\n'.join(f'{d},{c}' for d,c in zip(D['SIM0050']['dates'],D['SIM0050']['close'])))
  pg.goto('http://localhost:8625/#/analyze'); pg.wait_for_timeout(900); pg.evaluate("document.getElementById('an-imp').open=true"); pg.fill('#imp-name','0050 mine'); pg.set_input_files('#imp-px','/tmp/etf63.csv'); pg.click('#imp-go'); pg.wait_for_timeout(700)
  pg.goto('http://localhost:8625/#/strategy'); pg.wait_for_timeout(500); pg.select_option('#s-symbol','real:MY:0050_mine'); pg.wait_for_timeout(500); ok('imported ETF',pg.input_value('#s-tax')=='0.1' and total(D['SIM0050'],sma(D['SIM0050']['close']),.001) in card('#s-cards'))
  # Strategy Check runs with the same costs
  pg.goto('http://localhost:8625/#/check'); pg.wait_for_timeout(700); pg.select_option('#k-symbol','real:SIM0050'); pg.click('#k-run'); pg.wait_for_timeout(1500); a,z=int(pg.input_value('#k-a')),int(pg.input_value('#k-b')); L=sma(D['SIM0050']['close'],a,z); w=total(D['SIM0050'],L,.001); o=total(D['SIM0050'],L,.003); c=card('#k-meta')+' '+card('#k-tests'); ok(f'check {a}/{z}',w!=o and w in c,(w,o,c[:120]))
  b.close()
finally: srv.kill()
print('errs',errs)
