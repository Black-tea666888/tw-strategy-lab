# clicks everything on every page, watching for page errors, dead ends and layout jumps
import subprocess,time,random,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8600'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1)
P=['home','builder','check','markets','paper','dca','learn','stock','analyze','signals','alerts','sizer','challenge','strategy','portfolio','compare','optimize','robust','methods']
E={}
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for mob in (True,False):
   c=b.new_context(locale='zh-TW',viewport={'width':390 if mob else 1280,'height':844},is_mobile=mob,has_touch=mob,accept_downloads=True); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); cur=['']
   pg.on('pageerror',lambda e:E.setdefault(str(e)[:200]+' @'+(e.stack or '')[:200],cur[0])); pg.on('dialog',lambda d:d.accept('測試'))
   pg.on('console',lambda m:E.setdefault('console '+m.text[:200],cur[0]) if m.type=='error' and 'ERR_FAILED' not in m.text and 'Failed to load' not in m.text else None)
   pg.goto('http://localhost:8600/#/home'); pg.wait_for_timeout(2000)
   for h in P:
    pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(300)
    for k in range(45):
     cur[0]=h+' step %d'%k
     r=pg.evaluate("""()=>{document.querySelectorAll('.page.on details').forEach(d=>d.open=true);
      const L=[...document.querySelectorAll('.page.on button,.page.on select,.page.on input,.page.on th,.page.on summary')].filter(e=>e.offsetParent&&!e.disabled&&e.type!=='file');if(!L.length)return'';const e=L[Math.floor(Math.random()*L.length)];
      if(e.tagName==='SELECT'){e.selectedIndex=Math.floor(Math.random()*e.options.length);e.dispatchEvent(new Event('change',{bubbles:true}))}
      else if(e.type==='range'){e.value=+e.min+Math.random()*(e.max-e.min);e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}
      else if(e.type==='number'||e.type==='text'){const v=['','0','-5','1e9','abc','12.5','<b>x</b>','999999999999'];e.value=v[Math.floor(Math.random()*v.length)];e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}))}
      else e.click();return (e.id||e.textContent||e.tagName).slice(0,30)}""")
     cur[0]+=' '+str(r); pg.wait_for_timeout(35)
     t=pg.evaluate("(()=>{const x=document.querySelector('.page.on');const s=x?x.innerText:'';const m=s.match(/.{0,40}(NaN|undefined|Infinity|\\[object|\\{[a-z]\\}).{0,40}/);return m?m[0]:''})()")
     if t: E.setdefault('text '+t.replace('\n',' '),cur[0])
     if pg.evaluate("location.hash")!='#/'+h: pg.evaluate("h=>location.hash='#/'+h",h); pg.wait_for_timeout(150)
     if pg.evaluate("document.documentElement.scrollWidth>innerWidth"): E.setdefault('overflow '+h+str(mob),cur[0])
   c.close()
  b.close()
finally: srv.kill()
for k,v in E.items(): print(v,'=>',k)
print('done',len(E))
