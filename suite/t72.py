# A rule that trades by itself: starting it twice must not buy twice, and selling its shares by hand must not turn its result into a loss.
# Its profit is re-calculated here from the list of fills and the current price.
import subprocess,time,json,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8707'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
def rule(op,x): return {"e":[{"l":["close",1],"op":op,"r":["value",1]}],"x":[{"l":["close",1],"op":"lt" if op=='gt' else 'gt',"r":["value",x]}],"ej":"and","xj":"and","stop":0,"tp":0,"trail":0,"fill":"open","hold":0}
IN,IN2,OUT=rule('gt',1),rule('gt',0.5),rule('lt',1)
num=lambda s:float(s.replace(',','').replace('+',''))
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('en-US','zh-TW'):
    c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True,reduced_motion='reduce'); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
    g.goto('http://localhost:8707/#/builder'); g.wait_for_timeout(1200)
    st=lambda:json.loads(g.evaluate("localStorage.getItem('twlab-paper-v2')"))
    def start(S):
        g.evaluate("location.hash='#/home'"); g.wait_for_timeout(200)
        g.evaluate("s=>localStorage.setItem('twlab-bd-draft',JSON.stringify({s:s,sym:'SIM2001'}))",S); g.evaluate("location.hash='#/builder'"); g.reload(); g.wait_for_timeout(1400)
        g.select_option('#ba-sym','SIM2001',force=True); g.click('#ba-go'); g.wait_for_timeout(600)
    def skip(): g.click('#pt-auto [data-days="1"]'); g.wait_for_timeout(700)
    def shown(): return num(g.inner_text('#pt-auto .au-s>b'))
    def px(): return num(g.inner_text('#fl-px'))
    def fills(d): return sum((-1 if f['side']=='buy' else 1)*f['px']*f['qty']-f['fee'] for f in d['fills'])
    held=lambda d:d['pos'].get('SIM2001',{}).get('qty',0)
    start(IN); start(IN); d=st(); ok(loc+' started twice, one order waits',len(d['open'])==1 and len(d['auto'])==1,len(d['open']))
    skip(); d=st(); q=held(d); ok('about the chosen amount is invested',0<d['pos']['SIM2001']['cost']<=500000,d['pos'])
    ok('result matches the fills',abs(shown()-(fills(d)+q*px()))<1.5,(shown(),fills(d)+q*px()))
    start(IN); skip(); d=st(); ok('started again while holding: nothing more is bought',held(d)==q and len(d['fills'])==1 and d['auto'][0]['qty']==q,(held(d),q))
    ok('and its result goes on',abs(shown()-(fills(d)+q*px()))<1.5,shown())
    start(IN2); d=st(); ok('a changed rule takes over the shares and starts at zero',d['auto'][0]['qty']==q and shown()==0 and not d['open'],shown())
    start(IN); base=fills(st())+q*px()
    # sell half, then the rest, by hand; the market must be open
    g.click('#fl-go'); g.wait_for_timeout(500)
    if g.evaluate("JSON.parse(localStorage.getItem('twlab-paper-v2')).floor.step")<0: g.click('#fl-go'); g.wait_for_timeout(400)
    for w in (320,360,390,760,900):
        g.set_viewport_size({'width':w,'height':844}); g.wait_for_timeout(150)
        R=g.evaluate("['fl-skip','fl-go','fl-px','fl-clock'].map(i=>{const r=document.getElementById(i).getBoundingClientRect();return [r.left,r.right,r.top,r.bottom,r.height]})")
        ok('width %d: Pause and Skip are on the screen'%w,all(x[0]>=0 and x[1]<=w for x in R) and R[0][4]>=44 and R[1][4]>=44 and (R[0][1]<=R[1][0] or R[0][3]<=R[1][2]),[[round(y) for y in x[:2]] for x in R])
    g.set_viewport_size({'width':390,'height':844}); g.locator('#fl').screenshot(path='/tmp/t72_fl_%s.png'%loc)
    def sell(n):
        g.click('#pt-pos button[data-close]'); g.fill('#pt-qty',str(n)); g.click('#pt-submit'); g.click('#pt-ok'); g.wait_for_timeout(500)
        for _ in range(40):
            if not st()['open']: break
            g.wait_for_timeout(300)
    g.evaluate("window.__sb=document.querySelector('#pt-auto [data-stop]');window.__v=new Set();window.__iv=setInterval(()=>__v.add(document.querySelector('#pt-auto .au-s>b').textContent),50)"); g.wait_for_timeout(3000)
    ok('result moves with the price, Stop stays under the finger',g.evaluate("clearInterval(__iv),__v.size")>1 and g.evaluate("__sb.isConnected"),g.evaluate("__v.size"))
    half=q//2; sell(half); g.wait_for_timeout(300)
    if g.locator('#fl-go').get_attribute('class').find('primary')<0: g.click('#fl-go'); g.wait_for_timeout(300)
    d=st(); a=d['auto'][0]; ok('half sold by hand is counted',held(d)==q-half and a['qty']==q-half and abs(shown()-(fills(d)+(q-half)*px()-base))<1.5,(shown(),fills(d)+(q-half)*px()-base))
    g.click('#fl-go'); g.wait_for_timeout(200); sell(q-half); d=st(); ok('all sold by hand: no false loss',held(d)==0 and abs(shown()-(fills(d)-base))<1.5 and abs(shown())<60000,(shown(),fills(d)-base))
    n=len(d['fills']); skip(); skip(); d=st(); ok('it does not buy back what you sold before a new signal',held(d)==0 and len(d['fills'])==n and not d['open'],(held(d),len(d['fills'])-n))
    T=g.inner_text('#pt-auto'); ok('and says it waits','Waiting for a buy signal' in T if loc=='en-US' else '等' in T,T.replace('\n',' '))
    ok('fits the phone',g.evaluate('document.documentElement.scrollWidth')<=390)
    if loc=='en-US': ok('English only',not re.search('[\u4e00-\u9fff]',T))
    g.locator('#pt-auto').screenshot(path='/tmp/t72_%s.png'%loc)
    start(IN); d=st(); ok('pressing Start again buys at once',len(d['open'])==1 and d['open'][0]['side']=='buy' or held(d)>0,len(d['open']))
    start(OUT); d=st(); ok('a replaced rule leaves no order behind',all(o['auto']==d['auto'][0]['id'] for o in d['open']),d['open'])
  # computer: the row above the chart never jumps to another line while prices change
  for w in (800,1024,1100,1280,1440):
    c=b.new_context(locale='en-US',viewport={'width':w,'height':900},reduced_motion='reduce'); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.goto('http://localhost:8707/#/paper'); g.wait_for_timeout(1200); g.click('#fl-go'); g.wait_for_timeout(300)
    n=g.evaluate("(()=>{const e=document.getElementById('fl-chg'),px=document.getElementById('fl-px'),go=document.getElementById('fl-go'),s=new Set();for(const [a,b] of [['5.00','0.00%'],['1,234.00','▲ 123.50 +10.00%'],['455.50','▼ 4.00 -0.87%']]){px.textContent=a;e.textContent=b;const r=go.getBoundingClientRect();s.add(Math.round(r.x)+','+Math.round(r.y))}return [s.size,e.getBoundingClientRect().right<=document.getElementById('fl').getBoundingClientRect().right]})()")
    ok('width %d: Pause stays in place'%w,n==[1,True],n); c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
