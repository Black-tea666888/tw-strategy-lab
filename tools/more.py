import subprocess,time,sys
from playwright.sync_api import sync_playwright
from PIL import Image
srv=subprocess.Popen(['python3','-m','http.server','8691'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
L=sys.argv[1] if len(sys.argv)>1 else 'zh-TW'
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:print('ERR',e))
  pg.add_init_script("localStorage.setItem('twlab-lang','%s');localStorage.setItem('twlab-onboard','1')"%L); pg.goto('http://localhost:8691/#/home'); pg.wait_for_timeout(2500)
  shots=[]
  def sh(n,full=True): pg.screenshot(path='/tmp/m_%s.png'%n,full_page=full); shots.append(n)
  sh('home',False)
  pg.tap('#tab-more'); pg.wait_for_timeout(400); sh('sheet',False); pg.keyboard.press('Escape'); print('closed',pg.locator('#msheet.hide').count())
  for h in ['builder','check','markets','paper','dca','learn','stock','analyze','signals','alerts','sizer','challenge','strategy','portfolio','compare','optimize','robust','methods']:
    pg.goto('http://localhost:8691/#/'+h); pg.wait_for_timeout(700)
    if h=='check': pg.evaluate("document.getElementById('k-run').click()")
    if h=='builder': pg.fill('#nl-in','RSI 跌破 30 買進，突破 70 賣出，停損 8%'); pg.keyboard.press('Enter'); print(pg.evaluate("document.getElementById('bd-more').open"),pg.inner_text('#bd-plain'))
    pg.wait_for_timeout(1500); print(h,pg.evaluate('document.documentElement.scrollWidth')); sh(h)
  b.close()
 for g in range(0,len(shots),5):
  o=Image.new('RGB',(1500,1300),'white')
  for k,n in enumerate(shots[g:g+5]):
   j=Image.open('/tmp/m_%s.png'%n).convert('RGB');j=j.resize((295,int(j.height*295/j.width)));o.paste(j.crop((0,0,295,1300)),(k*300,0))
  o.save('/tmp/g%d.png'%(g//5))
finally: srv.kill()
