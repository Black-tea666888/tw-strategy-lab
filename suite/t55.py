# Real-world price files: exchange (Big5, one per month), OTC, Yahoo, Investing.com, European, Excel.
import subprocess,time,os,random,datetime as dt,json
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8615'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
O='/tmp/impf'; os.makedirs(O,exist_ok=True); random.seed(3); errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
R=[];d=dt.date(2026,7,1);p=1000.0
while d<dt.date(2026,12,20):
    if d.weekday()<5:
        o=p*(1+random.uniform(-.01,.01)); p*=1+random.uniform(-.03,.032); R.append((d,round(o,2),round(max(o,p)*1.004,2),round(min(o,p)*.996,2),round(p,2),random.randint(10**7,6*10**7)))
    d+=dt.timedelta(1)
def w(n,t,enc='utf-8'): open(O+'/'+n,'wb').write(t.encode(enc)); return O+'/'+n
f=lambda x:'{:,.2f}'.format(x)
M={}
for r in R: M.setdefault((r[0].year,r[0].month),[]).append(r)
tw=[]
for (y,m),L in M.items():
    t='"%d年%02d月 2330 台積電           各日成交資訊"\r\n"日期","成交股數","成交金額","開盤價","最高價","最低價","收盤價","漲跌價差","成交筆數","註記",\r\n'%(y-1911,m)
    for r in L: t+='"%d/%02d/%02d","%s","%s","%s","%s","%s","%s","+5.00","55,123","",\r\n'%(r[0].year-1911,r[0].month,r[0].day,'{:,}'.format(r[5]),'{:,}'.format(int(r[5]*r[4])),*[f(x) for x in r[1:5]])
    t+='"說明:"\r\n"符號說明:+/-/X表示漲/跌/不比價"\r\n'; tw.append(w('STOCK_DAY_2330_%d%02d.csv'%(y,m),t,'big5'))
otc=w('otc.csv','個股日成交資訊\n股票代號:6488\n日 期,成交張數,成交仟元,開盤,最高,最低,收盤,漲跌,筆數\n'+''.join('%d/%02d/%02d,"%s",1,%s,%s,%s,%s,1,1\n'%(r[0].year-1911,r[0].month,r[0].day,'{:,}'.format(r[5]//1000),*['"%s"'%f(x) for x in r[1:5]]) for r in R),'big5')
ya=w('yahoo.csv','Date,Open,High,Low,Close,Adj Close,Volume\n'+''.join('%s,%s,%s,%s,%s,%s,%d\n'%(r[0],*r[1:5],round(r[4]*.9,2),r[5]) for r in R)+'2026-12-21,null,null,null,null,null,null\n')
iv=w('investing.csv','\ufeff"Date","Price","Open","High","Low","Vol.","Change %"\n'+''.join('"%s","%s","%s","%s","%s","%.2fM","1.2%%"\n'%(r[0].strftime('%m/%d/%Y'),f(r[4]),f(r[1]),f(r[2]),f(r[3]),r[5]/1e6) for r in reversed(R)))
eu=w('eu.csv','date;open;high;low;close;volume\n'+''.join('%s;%s;%s;%s;%s;%d\n'%(r[0].strftime('%d/%m/%Y'),*r[1:5],r[5]) for r in R))
zhd=w('zh.csv','日期,收盘,开盘,高,低,交易量,涨跌幅\n'+''.join('%d年%d月%d日,%s,%s,%s,%s,%.2fM,1%%\n'%(r[0].year,r[0].month,r[0].day,'"%s"'%f(r[4]),'"%s"'%f(r[1]),'"%s"'%f(r[2]),'"%s"'%f(r[3]),r[5]/1e6) for r in R))
sp=w('split.csv','date,close\n'+''.join('%s,%s\n'%(r[0],round(r[4]/(4 if i>60 else 1),2)) for i,r in enumerate(R)))
xl=O+'/a.csv'; open(xl,'wb').write(b'PK\x03\x04junk')
C=[r[4] for r in R]; D=[str(r[0]) for r in R]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept())
  pg.goto('http://localhost:8615/#/builder'); pg.wait_for_timeout(1800); pg.tap('#bd-own'); pg.wait_for_timeout(700); ok('link opens the import box',pg.evaluate("location.hash")=='#/analyze' and pg.is_visible('#imp-px'))
  def imp(n,files,name=None):
    if name: pg.fill('#imp-name',name)
    pg.set_input_files('#imp-px',files); pg.click('#imp-go'); pg.wait_for_timeout(500); m=pg.inner_text('#imp-msg'); L=json.loads(pg.evaluate("localStorage.getItem('twlab-mydata')||'[]'")); return m,(L[-1] if L else None)
  m,x=imp('twse',tw); ok('exchange files, Big5, one per month',x and x['name']=='2330 台積電' and x['dates']==D and x['close']==C and x['open']==[r[1] for r in R] and x['high']==[r[2] for r in R] and x['low']==[r[3] for r in R] and x['volume']==[r[5] for r in R],(m,x and x['name'],x and len(x['dates']),len(D)))
  pg.click('#imp-use'); pg.wait_for_timeout(900); ok('goes to the builder with it',pg.evaluate("location.hash")=='#/builder' and pg.evaluate("document.getElementById('bd-symbol').value").startswith('real:MY:2330') and '匯入' in pg.inner_text('#bd-money'),pg.inner_text('#bd-money')); pg.goto('http://localhost:8615/#/analyze'); pg.wait_for_timeout(500); pg.evaluate("document.getElementById('an-imp').open=true")
  for n,fl,v in (('OTC',otc,1000),('Yahoo',ya,1),('Investing',iv,0),('European',eu,1),('zh Investing',zhd,0)):
    m,x=imp(n,fl,'檔案'+n); vol=[r[5] for r in R]; ok(n,x and x['name'].startswith('檔案') and x['dates']==D and x['close']==C and x['open']==[r[1] for r in R] and (x['high']==[r[2] for r in R]) and (all(abs(a-q)<=(5001 if v==0 else 0) for a,q in zip(x['volume'],vol)) if v!=1000 else x['volume']==[q//1000 for q in vol]),(m,x and (x['name'],x['dates'][:2],x['close'][:2],x['high'][:2],(x['volume'] or [])[:2])))
  m,x=imp('split',sp,'分割'); ok('sees the split','4 股' in m and D[61] in m and '11%' not in m,m); pg.click('#imp-fix'); pg.wait_for_timeout(400); L=[y for y in json.loads(pg.evaluate("localStorage.getItem('twlab-mydata')")) if y['name']=='分割'][-1]
  ok('puts the split right',all(abs(a-q/4)<.006 for a,q in zip(L['close'],C)) and not pg.is_visible('#imp-fix'),pg.inner_text('#imp-msg'))
  gap=w('gap.csv','date,close\n'+''.join('%s,%s\n'%(r[0],round(r[4]*(.8 if i>60 else 1),2)) for i,r in enumerate(R))); m,x=imp('gap',gap,'缺口'); ok('a big drop is not called a split','1 天' in m and not pg.is_visible('#imp-fix'),m)
  m,_=imp('xls',xl,'x'); ok('explains Excel files','Excel' in m,m)
  m,_=imp('one',tw[0],'一個月'); ok('one month is too short','一次選多個' in m,m); pg.screenshot(path='/tmp/imp55.png')
  ok('no sideways scroll',pg.evaluate('document.documentElement.scrollWidth')<=390); b.close()
finally: srv.kill()
print('errs',errs)
