import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8665'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
errs=[]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1440,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
  pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1')")
  pg.goto('http://localhost:8665/#/home'); pg.wait_for_timeout(1500)
  pg.keyboard.press('Control+k'); pg.wait_for_timeout(300); print('open', pg.is_visible('#cmd'), pg.locator('.cmd-it').count())
  pg.keyboard.type('健檢'); pg.wait_for_timeout(200); print('q 健檢:', [x.replace('\n',' ') for x in pg.locator('.cmd-it').all_inner_texts()[:4]])
  pg.keyboard.press('Enter'); pg.wait_for_timeout(500); print('hash', pg.evaluate('location.hash'), 'closed', pg.is_hidden('#cmd'))
  pg.keyboard.press('/'); pg.wait_for_timeout(200); pg.keyboard.type('sim2003'); pg.wait_for_timeout(200); pg.keyboard.press('Enter'); pg.wait_for_timeout(800); print('stock', pg.evaluate('location.hash'), pg.input_value('#st-symbol'))
  pg.click('#cmd-btn'); pg.keyboard.type('KD 黃金交叉買進'); pg.wait_for_timeout(200); print('strategy item:', pg.locator('.cmd-it').first.inner_text().replace('\n',' '))
  pg.screenshot(path='/tmp/cmd.png'); pg.keyboard.press('Enter'); pg.wait_for_timeout(1200); print('built', pg.evaluate('location.hash'), pg.inner_text('#nl-msg')[:20])
  pg.click('body', position={'x':5,'y':600}); pg.keyboard.press('g'); pg.keyboard.press('a'); pg.wait_for_timeout(400); print('g a ->', pg.evaluate('location.hash'))
  pg.keyboard.press('Shift+?'); pg.wait_for_timeout(300); print('help rows', pg.locator('.cmd-it.kb').count()); pg.keyboard.press('Escape'); pg.wait_for_timeout(200); print('esc closed', pg.is_hidden('#cmd'))
  pg.click('#cmd-btn'); pg.keyboard.type('深色'); pg.keyboard.press('Enter'); pg.wait_for_timeout(300); print('dark', pg.evaluate("document.documentElement.getAttribute('data-theme')"))
  m=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); m.route('**/gstatic.com/**',lambda r:r.abort()); m.add_init_script("localStorage.setItem('twlab-lang','zh-TW')")
  m.goto('http://localhost:8665/#/home'); m.wait_for_timeout(1200); m.tap('#tab-more'); m.wait_for_timeout(300); print('mobile iw', m.evaluate('innerWidth'), m.is_visible('#cmd-in')); m.screenshot(path='/tmp/cmdm.png')
  b.close()
finally: srv.kill()
print('errs',errs)
