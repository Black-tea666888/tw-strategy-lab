import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8695'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
P=['home','builder','check','markets','paper','dca','learn','stock','analyze','signals','alerts','sizer','challenge','strategy','portfolio','compare','optimize','robust','methods']
U='http://localhost:8695/'
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  def page(loc,w,h,mob=False,init=''):
    c=b.new_context(locale=loc,viewport={'width':w,'height':h},is_mobile=mob,has_touch=mob); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
    if init: pg.add_init_script(init)
    pg.goto(U+'#/home'); pg.wait_for_timeout(1500); return pg
  for loc,want in [('zh-TW','zh-Hant'),('zh-HK','zh-Hant'),('zh-CN','zh-Hans'),('ja-JP','en'),('en-US','en')]:
    pg=page(loc,1280,900); ok('first visit '+loc,pg.evaluate('document.documentElement.lang')==want)
    if loc=='zh-TW':
      ok('dark by default',pg.evaluate("document.documentElement.dataset.theme")=='dark'); pg.click('#theme-btn'); pg.reload(); pg.wait_for_timeout(1000); ok('light remembered',pg.evaluate("document.documentElement.dataset.theme")!='dark')
    if loc=='en-US': ok('three languages',pg.locator('#lang-select option').count()==3)
    pg.context.close()
  pg=page('zh-TW',1280,900,init="localStorage.setItem('twlab-lang','ja')"); ok('removed language falls back',pg.evaluate('document.documentElement.lang')=='en'); pg.context.close()
  for w,h,m in [(320,640,True),(390,844,True),(820,1180,True),(1280,900,False)]:
    pg=page('zh-TW',w,h,m); bad=[]
    for n in P:
      pg.evaluate("location.hash='#/%s'"%n); pg.wait_for_timeout(350)
      pg.evaluate("document.querySelectorAll('.page.on details').forEach(d=>d.open=true)"); pg.wait_for_timeout(120)
      if pg.evaluate('document.documentElement.scrollWidth')>w: bad.append(n)
    ok('no sideways scroll %d'%w,not bad,bad)
    if w==1280:
      ok('desktop hides dock',not pg.is_visible('#tabbar')); pg.evaluate("location.hash='#/robust'"); pg.wait_for_timeout(400); ok('side menu opens on an advanced page',pg.evaluate("document.getElementById('side-more').open") and pg.is_visible('aside.side a.on'))
      pg.evaluate("location.hash='#/signals'"); pg.wait_for_timeout(500); ok('signals start at 20/60',pg.evaluate("[document.getElementById('sg-a').value,document.getElementById('sg-b').value].join()")=='20,60')
    else:
      ok('one menu on small screens %d'%w,pg.is_visible('#tabbar') and not pg.is_visible('nav.main') and not pg.is_visible('aside.side'))
      pg.tap('#tab-more'); pg.wait_for_timeout(300); ok('sheet opens %d'%w,pg.is_visible('#msheet')); ok('every tool in sheet',pg.evaluate("[...new Set([...document.querySelectorAll('#msheet a')].map(a=>a.hash))].length")==18)
      pg.tap('#ms-search'); pg.wait_for_timeout(300); ok('search from sheet',pg.is_visible('#cmd-in') and not pg.is_visible('#msheet')); pg.keyboard.press('Escape'); pg.wait_for_timeout(200)
      pg.tap('#tab-more'); pg.wait_for_timeout(250); pg.locator('#msheet [data-for=theme-btn]').tap(); pg.wait_for_timeout(300); ok('theme from sheet',pg.evaluate("document.documentElement.dataset.theme")!='dark')
      pg.wait_for_selector('#msheet',state='hidden',timeout=5000) # it closes by itself after a choice
      pg.tap('#tab-more'); pg.wait_for_timeout(250); pg.locator('#msheet [data-for=mkt]').tap(); pg.wait_for_timeout(300); ok('market hours from sheet',pg.is_visible('#mkt-pop')); pg.keyboard.press('Escape')
      pg.reload(); pg.wait_for_timeout(1200); pg.tap('#tab-more'); pg.wait_for_timeout(250); pg.locator('#msheet a[href="#/dca"]').tap(); pg.wait_for_timeout(400); ok('sheet link',not pg.is_visible('#msheet') and pg.is_visible('.page.on[data-page=dca]'))
    pg.context.close()
  b.close()
finally: srv.kill()
print('errs',errs)
