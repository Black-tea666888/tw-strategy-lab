import subprocess,time,json,math
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8687'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
num=lambda s:float(''.join(c for c in s if c in '0123456789.-'))
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:print('ERR',e))
  pg.add_init_script("localStorage.setItem('twlab-lang','en');localStorage.setItem('twlab-onboard','1')"); pg.goto('http://localhost:8687/#/dca'); pg.wait_for_timeout(1500)
  print('years options',pg.evaluate("[...document.querySelectorAll('#dca-yrs option')].map(o=>o.value)"))
  for sym,amt in [('SIM0050',10000),('SIM2001',5000)]:
    pg.evaluate("([s,a])=>{const e=document.getElementById('dca-symbol');e.value=s;e.dispatchEvent(new Event('change'));const x=document.getElementById('dca-amt');x.value=a;x.dispatchEvent(new Event('input'));x.dispatchEvent(new Event('change'))}",[sym,amt]); pg.wait_for_timeout(1500)
    y=float(pg.input_value('#dca-yrs')); fr=pg.is_checked('#dca-frac'); d=json.load(open('data/prices/%s.json'%sym)); c,dt=d['close'],d['dates']; st=max(0,len(c)-round(y*252)); cash=sh=inv=fee=0; last=None
    for i in range(st,len(c)):
      if dt[i][:7]!=last:
        last=dt[i][:7]; cash+=amt; inv+=amt; f=lambda v:max(1,math.floor(v*.001425+1e-9))
        q=(cash-f(cash))/c[i] if fr else math.floor((cash-f(cash))/c[i])
        if not fr:
          while q*c[i]+f(q*c[i])>cash: q-=1
        if q>0: v=q*c[i]; cash-=v+f(v); fee+=f(v); sh+=q
    print(sym,'frac',fr,'mine invested %d value %.2f fee %d lump %.2f'%(inv,sh*c[-1]+cash,fee,inv/c[st]*c[-1]),'| page',[x.split('\n')[1] if '\n' in x else x for x in pg.locator('#dca-cards .card').all_inner_texts()][:6], pg.locator('#dca-cards .v').all_inner_texts())
  # paper: buy, sell, cash identity
  pg.evaluate("location.hash='#/paper'"); pg.wait_for_timeout(600); print(pg.evaluate("document.querySelector('[data-page=paper]').innerText").replace('\n',' ')[:500])
  b.close()
finally: srv.kill()
