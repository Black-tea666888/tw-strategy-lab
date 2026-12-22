# Chinese modes show no leftover English sentences; both check pages judge a rule with few trades the same way.
import subprocess,time,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8698'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
JS=r"""(()=>{const o=[];const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;while(n=w.nextNode()){const p=n.parentElement;if(!p||p.closest('script,style,#lang-select,option[value^="real:"]'))continue;const s=n.textContent.trim();if(/[A-Za-z]{3,}[ ,.]+[A-Za-z]{2,}[ ,.]+[A-Za-z]{2,}/.test(s)&&!/[\u4e00-\u9fff]/.test(s)&&!/^(TW Strategy Lab|© )/.test(s))o.push(s.slice(0,90))}
document.querySelectorAll('[placeholder],[title],[aria-label]').forEach(e=>['placeholder','title','aria-label'].forEach(a=>{const v=e.getAttribute(a);if(v&&/[A-Za-z]{3,} [A-Za-z]{2,}/.test(v)&&!/[\u4e00-\u9fff]/.test(v)&&!/TW Strategy/.test(v))o.push(a+': '+v.slice(0,90))}));return o})()"""
P=['home','builder','check','markets','paper','dca','learn','stock','analyze','signals','alerts','sizer','challenge','strategy','portfolio','compare','optimize','robust','methods']
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','zh-CN'):
    c=b.new_context(locale=loc,viewport={'width':1280,'height':900}); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8698/#/home'); pg.wait_for_timeout(2000); S=set()
    for h in P:
      pg.evaluate("location.hash='#/%s'"%h); pg.wait_for_timeout(450)
      if h=='builder':
        for x in ('#bk-run','#bt-run','#bs-run'): pg.click(x); pg.wait_for_timeout(900)
        few=pg.inner_text('#bk-grade')
      if h=='check':
        ok('check opens with a real grade '+loc,'太少' not in pg.inner_text('#k-grade'),pg.inner_text('#k-meta')); pg.evaluate("for(const [i,v] of [['k-a',20],['k-b',60]]){const e=document.getElementById(i);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}"); pg.wait_for_timeout(700); f2=pg.inner_text('#k-grade')
      if h=='paper': ok('red buys in Taiwan '+loc,pg.evaluate("getComputedStyle(document.querySelector('#pt-side button.on')).backgroundColor")=='rgb(196, 48, 43)')
      if h=='robust': pg.click('#r-run'); pg.wait_for_timeout(600)
      for x in pg.evaluate(JS): S.add(h+' '+x)
    seen={}; [seen.setdefault(x.split(' ',1)[1],x) for x in sorted(S)]
    ok('no English sentences in '+loc,not seen,list(seen.values())[:25]); ok('few trades judged alike '+loc,few==f2 and '太少' in few,(few,f2)); c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
