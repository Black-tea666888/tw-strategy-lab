import subprocess,time
from playwright.sync_api import sync_playwright
pages=['home','analyze','challenge','alerts','builder','markets','stock','dca','learn','paper','signals','sizer','check','strategy','portfolio','optimize','compare','robust','methods']
srv=subprocess.Popen(['python3','-m','http.server','8672'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
JS=r"""(()=>{const out=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const s=n.textContent.trim();const p=n.parentElement;if(!p||p.closest('script,style,#lang-select'))continue;if(/[぀-ヿ一-鿿]/.test(s))out.push(s.slice(0,60)+' <'+p.tagName+'#'+p.id+'>')}
document.querySelectorAll('[placeholder],[title],[aria-label]').forEach(e=>{['placeholder','title','aria-label'].forEach(a=>{const v=e.getAttribute(a);if(v&&/[一-鿿]/.test(v))out.push(a+':'+v)})});return out})()"""
allu=set()
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); pg=b.new_page(viewport={'width':1280,'height':900}); pg.route('**/gstatic.com/**',lambda r:r.abort())
  pg.add_init_script("localStorage.setItem('twlab-lang','en');localStorage.setItem('twlab-onboard','1')")
  pg.goto('http://localhost:8672/#/home'); pg.wait_for_timeout(1800)
  for name in pages:
    pg.evaluate("location.hash='#/%s'"%name); pg.wait_for_timeout(800)
    for s in pg.evaluate(JS): allu.add(name+': '+s)
  b.close()
finally: srv.kill()
for s in sorted(allu): print(s)
