# Saved strategies table equals each strategy's own result; failed checks offer one thing to try.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8609'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); pg.on('dialog',lambda d:d.accept()); pg.goto('http://localhost:8609/#/builder'); pg.wait_for_timeout(2000)
  ok('empty at first',pg.inner_text('#bd-mine')==''); pg.evaluate("document.getElementById('bd-keep').open=true"); W={}
  for n,q in (('均線','月線上揚買進，跌破月線賣出'),('<b>RSI</b>','RSI 低於 30 買進，高於 70 賣出'),('停損','站上季線買進，停損 8%，停利 20%')):
    pg.fill('#nl-in',q); pg.keyboard.press('Enter'); pg.wait_for_timeout(600); pg.fill('#bd-name',n); pg.click('#bd-save'); pg.wait_for_timeout(150)
    k=re.findall(r'-?[\d.]+%',pg.inner_text('#bd-cards')); W[n]=k[0]
  R=[r.inner_text().split('\t') for r in pg.locator('#bd-mine tbody tr').all()]; g={r[0].strip():r[1].strip().lstrip('+') for r in R}; ok('table equals each result',all(g[n]==v for n,v in W.items()) and len(R)==4,(g,W))
  v=[float(r[1].strip().rstrip('%')) for r in R]; ok('best first',v==sorted(v,reverse=True),v); pg.screenshot(path='/tmp/mine.png',full_page=True)
  pg.locator('#bd-mine button',has_text='均線').click(); pg.wait_for_timeout(500); ok('row opens the strategy','20 日漲跌幅' in pg.inner_text('#bd-plain') and W['均線'] in pg.inner_text('#bd-cards'))
  pg.evaluate("const e=document.getElementById('bd-symbol');e.value='real:SIM2003';e.dispatchEvent(new Event('change'))"); pg.wait_for_timeout(400); ok('follows the symbol','SIM2003' in pg.inner_text('#bd-mine'))
  ok('no sideways scroll',pg.evaluate('document.documentElement.scrollWidth')<=390)
  pg.evaluate("location.hash='#/check'"); pg.wait_for_timeout(900); f=pg.locator('#k-tests .tag.no').count(); ok('one tip for each failed check',f>0 and pg.locator('#k-tests .try').count()==f,f); pg.screenshot(path='/tmp/tip.png',full_page=True)
  b.close()
finally: srv.kill()
print('errs',errs)
