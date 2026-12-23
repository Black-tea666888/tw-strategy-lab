# Advanced pages: one plain conclusion on top, second-level numbers folded on phones, folded charts drawn when opened.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8620'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
INK="id=>{const c=document.getElementById(id);if(!c.width||!c.clientWidth)return 0;const d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let n=0;for(let i=3;i<d.length;i+=4)if(d[i])n++;return n}"
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  def mk(loc,**k):
      c=b.new_context(locale=loc,reduced_motion='reduce',**k); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); return g
  pg=mk('zh-TW',viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
  go=lambda g,h:(g.evaluate("h=>location.hash='#/'+h",h),g.wait_for_timeout(500))
  pg.goto('http://localhost:8620/#/home'); pg.wait_for_timeout(1500)
  for h,cv in (('strategy','s-dd'),('portfolio','p-dd')):
      go(pg,h); d=pg.locator('.page.on details.deep'); ok(h+' folded on a phone',d.count()==1 and d.get_attribute('open') is None)
      pg.evaluate("document.querySelector('.page.on details.deep').scrollIntoView({block:'center',behavior:'instant'})"); pg.wait_for_timeout(300); y=pg.evaluate("scrollY"); d.locator('summary').first.click(); pg.wait_for_timeout(400)
      ok(h+' chart drawn when opened',pg.evaluate(INK,cv)>500); ok(h+' does not jump',abs(pg.evaluate('scrollY')-y)<5)
  ok('reset zoom hidden until zoomed',not pg.is_visible('#p-zoomreset'))
  go(pg,'compare'); tx=pg.inner_text('#c-money'); rows=pg.eval_on_selector_all('#c-table tbody tr','r=>r.map(x=>[...x.cells].map(c=>c.innerText))')
  R=rows; rows=rows[:3]; num=lambda s:float(re.sub(r'[^0-9.\-]','',s)); hold=num(re.search(r'（(.*?)%）',tx).group(1)); win=sum(num(r[2])>hold for r in rows); best=max(rows,key=lambda r:num(r[2]))
  ok('compare sentence matches the table',(('有 %d 個'%win) in tx if win else '都沒有贏過' in tx) and best[0] in tx and best[2] in tx,tx)
  ok('buy and hold is in the table',len(R)==4 and num(R[3][2])==hold and '買進持有' in R[3][0],R[3])
  go(pg,'optimize'); tx=pg.inner_text('#o-money'); v=pg.eval_on_selector_all('#o-grid td.heat','r=>r.map(x=>parseInt(x.innerText))'); ok('map sentence matches the grid',f'{len(v)} 種' in tx and f'{min(v)}% 到 {max(v)}%' in tx,tx)
  ok('map fits the phone',pg.evaluate("(()=>{const e=document.querySelector('#o-grid').parentNode;return e.scrollWidth-e.clientWidth})()")<=1)
  go(pg,'robust'); pg.wait_for_timeout(500); tx=pg.inner_text('#r-money'); pg.locator('.page.on details.deep summary').first.click(); pg.wait_for_timeout(200); v=pg.evaluate("[...document.querySelectorAll('#r-seeds tbody tr')].map(r=>parseFloat(r.cells[1].textContent.replace(/[^0-9.\\-]/g,'')))"); ok('scenario sentence matches the runs',f'有 {sum(x>0 for x in v)} 種賺錢' in tx and len(v)==50,tx)
  go(pg,'dca'); tx=pg.inner_text('#dca-cards'); ok('no decimals on TWD totals',re.search(r'(?m)^360,000$',tx) and not re.search(r'\d,\d\d\d\.\d\d',tx),tx.replace('\n',' ')[:120])
  for h in ('strategy','portfolio','compare','optimize','robust','dca'):
      go(pg,h); ok(h+' no sideways scroll',pg.evaluate('document.documentElement.scrollWidth')<=390); ok(h+' no internal number in the title','編號' not in pg.inner_text('.page.on h1'))
  de=mk('en-US',viewport={'width':1280,'height':900}); de.goto('http://localhost:8620/#/strategy'); de.wait_for_timeout(1500)
  ok('open on a computer',de.evaluate("document.querySelector('.page.on details.deep').open") and de.evaluate(INK,'s-dd')>500)
  for h in ('compare','optimize','robust'):
      go(de,h); t=de.inner_text('.page.on'); ok(h+' fully English',not re.search(r'[\u4e00-\u9fff]',t))
  b.close()
finally: srv.kill()
print('errs',errs)
