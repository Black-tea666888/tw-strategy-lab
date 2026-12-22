import subprocess,time,datetime,random
from playwright.sync_api import sync_playwright
def csv(n,f):
    d=datetime.date(2022,1,3);r=['Date,Open,High,Low,Close,Volume'];p=100;random.seed(1);k=0
    while k<n:
        if d.weekday()<5: p*=1+random.gauss(0.001,.01); r.append(f'{d},{p:.2f},{p*1.01:.2f},{p*.99:.2f},{p:.2f},{1000+k}');k+=1
        d+=datetime.timedelta(1)
    open(f,'w').write('\n'.join(r))
srv=subprocess.Popen(['python3','-m','http.server','8681'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for n in [200,750,1000]:
   csv(n,'/tmp/my%d.csv'%n); pg=b.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:print('ERR',e)); pg.goto('http://localhost:8681/#/analyze'); pg.wait_for_timeout(1300)
   pg.evaluate("document.querySelectorAll('details').forEach(d=>d.open=true)"); pg.set_input_files('#imp-px','/tmp/my%d.csv'%n); pg.fill('#imp-name','abc'); pg.click('#imp-go'); pg.wait_for_timeout(600); print(n,'import:',pg.inner_text('#imp-msg'))
   pg.evaluate("location.hash='#/builder'"); pg.wait_for_timeout(700)
   print('  in list',pg.evaluate("[...document.querySelectorAll('#bd-symbol option')].map(o=>o.value).filter(v=>v.includes('MY'))"))
   try:
    pg.evaluate("(()=>{const s=document.getElementById('bd-symbol');s.value='real:MY:abc';s.dispatchEvent(new Event('change'))})()"); pg.wait_for_timeout(3000)
    print('  shown', pg.input_value('#bd-symbol'), pg.inner_text('#bd-live') , '| trade0', pg.locator('#bd-trades tbody tr').first.inner_text().replace('\t',' ')[:60])
    for h,s in [('strategy','s-symbol'),('check','k-symbol')]:
     pg.evaluate("location.hash='#/%s'"%h); pg.wait_for_timeout(500); pg.evaluate("(()=>{const s=document.getElementById('%s');s.value='real:MY:abc';s.dispatchEvent(new Event('change'))})()"%s); pg.wait_for_timeout(400)
     if h=='check': pg.click('#k-run'); pg.wait_for_timeout(1000); print('  check',pg.inner_text('#k-meta'))
     else: print('  strategy',pg.inner_text('#s-cards').replace('\n',' ')[:90])
   except Exception as e: print('  X',str(e)[:150])
   pg.close()
  b.close()
finally: srv.kill()
