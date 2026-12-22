# The money sentence on the builder agrees with the result cards.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8599'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','en-US'):
    c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8599/#/builder'); pg.wait_for_timeout(2500)
    for sym in ('real:SIMIDX','real:SIM2005','sim:0'):
      pg.evaluate("s=>{const e=document.getElementById('bd-symbol');e.value=s;e.dispatchEvent(new Event('change'));document.getElementById('bd-run').click()}",sym); pg.wait_for_timeout(900)
      m=pg.inner_text('#bd-money'); N=[int(x.replace(',','')) for x in re.findall(r'\d[\d,]{4,}',m)]; cards=pg.inner_text('#bd-cards'); P=[float(x) for x in re.findall(r'(-?[\d.]+)%',cards)]
      ok(loc+' '+sym,N[0]==100000 and abs(N[1]-100000*(1+P[0]/100))<=6 and N[2]<=min(100000,N[1]) and abs(N[3]-100000*(1+P[1]/100))<=6 and N[2]>=100000*(1+min(P)/100)-6,(m.replace('\n',' '),P[:4]))
    if loc=='zh-TW': pg.screenshot(path='/tmp/ml.png'); 
    c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
