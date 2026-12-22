import subprocess,time,json
from playwright.sync_api import sync_playwright
pages=['home','analyze','challenge','alerts','builder','markets','stock','dca','learn','paper','signals','sizer','check','strategy','portfolio','optimize','compare','robust','methods']
srv=subprocess.Popen(['python3','-m','http.server','8680'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(0.8)
JS=r"""(()=>{const root=document.querySelector('.page.on');const vis=e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'};
const id=e=>e.tagName+'#'+e.id+'.'+String(e.className.baseVal||e.className).slice(0,20)+':'+e.textContent.trim().slice(0,18);
const small=[...root.querySelectorAll('button,a,input,select')].filter(e=>vis(e)&&!e.closest('p,li,td')).filter(e=>{const r=e.getBoundingClientRect();return r.height<30&&e.type!=='checkbox'&&e.type!=='range'}).map(id);
const nolab=[...root.querySelectorAll('input,select,textarea')].filter(e=>vis(e)&&!e.labels?.length&&!e.getAttribute('aria-label')).map(id);
const noname=[...document.querySelectorAll('button,a')].filter(e=>vis(e)&&!e.textContent.trim()&&!e.getAttribute('aria-label')&&!e.title).map(id);
const canv=[...root.querySelectorAll('canvas')].filter(e=>vis(e)&&!e.getAttribute('aria-label')&&!e.getAttribute('role')).map(e=>e.id);
const lum=c=>{c=c.map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*c[0]+.7152*c[1]+.0722*c[2]};
const P=s=>{const m=s.match(/[\d.]+/g);return m?m.map(Number):[0,0,0,0]};
const bg=e=>{while(e){const cs=getComputedStyle(e);if(cs.backgroundImage!=='none')return null;const b=P(cs.backgroundColor);if(b.length<4||b[3]>.98)return b;if(b[3]>0)return null;e=e.parentElement}return [255,255,255]};
const low=new Set();const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const e=n.parentElement;if(!n.textContent.trim()||!vis(e)||e.closest('option,script,style'))continue;const b=bg(e);if(!b)continue;const f=P(getComputedStyle(e).color);const a=lum(f),c=lum(b);const r=(Math.max(a,c)+.05)/(Math.min(a,c)+.05);if(r<4)low.add(r.toFixed(1)+' '+id(e))}
return {small:small.slice(0,6),nolab,noname,canv,low:[...low].slice(0,6)}})()"""
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for th in ['light','dark']:
   pg=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True); pg.route('**/gstatic.com/**',lambda r:r.abort())
   pg.on('pageerror',lambda e:print('ERR',e)); pg.on('console',lambda m:print('CON',m.text[:120]) if m.type=='error' and 'ERR_FAILED' not in m.text else None)
   pg.add_init_script("localStorage.setItem('twlab-lang','zh-TW');localStorage.setItem('twlab-onboard','1');localStorage.setItem('twlab-theme','%s')"%th)
   pg.goto('http://localhost:8680/#/home'); pg.wait_for_timeout(1500)
   for name in pages:
    t=time.time(); pg.evaluate("location.hash='#/%s'"%name); pg.wait_for_timeout(700)
    ms=pg.evaluate("(()=>{const a=performance.now();dispatchEvent(new HashChangeEvent('hashchange'));return Math.round(performance.now()-a)})()")
    r=pg.evaluate(JS); r={k:v for k,v in r.items() if v}; print(th,name,ms,'ms',json.dumps(r,ensure_ascii=False))
   pg.close()
  b.close()
finally: srv.kill()
