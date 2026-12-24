# 3D views fill their stage at every angle without being cut; full screen opens and closes every way; pinch zooms; slow devices really drop resolution.
import subprocess,time,re,io
from playwright.sync_api import sync_playwright
from PIL import Image
srv=subprocess.Popen(['python3','-m','http.server','8627'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
GRAB="""i=>new Promise(r=>{const c=document.querySelector(i+' canvas'),f=()=>{const k=document.createElement('canvas');k.width=c.clientWidth;k.height=c.clientHeight;const x=k.getContext('2d');x.drawImage(c,0,0,k.width,k.height);const d=x.getImageData(0,0,k.width,k.height).data;let a=1e9,b=-1,t=1e9,o=-1;for(let y=0;y<k.height;y++)for(let z=0;z<k.width;z++)if(d[(y*k.width+z)*4+3]>110){a=Math.min(a,z);b=Math.max(b,z);t=Math.min(t,y);o=Math.max(o,y)}r([a,b,t,o,k.width,k.height])};
 const e=(t,x)=>c.dispatchEvent(new PointerEvent(t,{pointerId:9,isPrimary:true,pointerType:'touch',bubbles:true,clientX:x,clientY:300}));e('pointerdown',100);e('pointermove',100+STEP/2);e('pointermove',100+STEP);requestAnimationFrame(()=>{f();setTimeout(()=>e('pointerup',100+STEP),120)})})"""
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  def mk(w,h,url,**k):
      c=b.new_context(locale='zh-TW',viewport={'width':w,'height':h},has_touch=True,is_mobile=w<900,**k); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e))); g.goto('http://localhost:8627/#/'+url); g.wait_for_timeout(1500); return g
  ready="i=>{const e=document.querySelector(i+' .rl-say');return e&&e.innerText.length>5&&!document.querySelector(i).classList.contains('busy')}"
  for w,h in ((360,740),(390,844),(820,1180),(1280,820)):
   for url,i in (('home','#h-relief'),('optimize','#o-relief'),('markets','#m-city')):
      g=mk(w,h,url)
      if url=='markets': g.click('#m-view [data-v=city]')
      g.wait_for_function(ready,arg=i,timeout=20000); g.evaluate("i=>document.querySelector(i).scrollIntoView({behavior:'instant',block:'center'})",i); g.wait_for_timeout(1600); cov=[];cut=0
      for q in range(4):
          a,z,t,o,W,H=g.evaluate(GRAB.replace('STEP','110'),i); g.wait_for_timeout(250); cov.append(max((z-a)/W,(o-t)/H)); cut+=(a<3 or z>W-4 or t<3 or o>H-3)
      ok(f'{w} {url} fills the stage',min(cov)>.74 and not cut,([round(x,2) for x in cov],cut)); ok(f'{w} {url} no sideways scroll',g.evaluate('document.documentElement.scrollWidth')<=w); g.context.close()
  g=mk(390,844,'home'); g.wait_for_function(ready,arg='#h-relief',timeout=20000); S="document.querySelector('#h-relief').scrollIntoView({behavior:'instant',block:'center'})"; g.evaluate(S); g.wait_for_timeout(1500); y=g.evaluate('scrollY')
  full=lambda:g.evaluate("document.querySelector('.relief.full')?(()=>{const r=document.querySelector('.relief.full').getBoundingClientRect();return r.left===0&&r.top===0&&r.width===innerWidth&&r.height===innerHeight&&document.elementFromPoint(195,800).closest('.relief')!==null})():false")
  home=lambda:g.evaluate("!document.querySelector('.relief.full')&&document.querySelector('.hero-viz #h-relief')!==null&&!document.body.classList.contains('rl-lock')")
  for n,close in (('the button',lambda:g.click('#h-relief .rl-full')),('the back gesture',lambda:g.go_back()),('Escape',lambda:g.keyboard.press('Escape'))):
      g.click('#h-relief .rl-full'); g.wait_for_timeout(400); a=full(); close(); g.wait_for_timeout(400); ok('full screen closes with '+n,a and home() and '#/home' in g.url and abs(g.evaluate('scrollY')-y)<3,(a,home(),g.evaluate('scrollY')-y))
  g.click('#h-relief .rl-full'); g.wait_for_timeout(500); r=g.locator('#h-relief canvas').bounding_box(); g.touchscreen.tap(r['x']+190,r['y']+r['height']*.5); g.wait_for_timeout(300); t=re.search(r'短 (\d+) 天、長 (\d+) 天',g.inner_text('#h-relief .rl-say')).groups(); g.click('#h-relief .rl-go'); g.wait_for_timeout(1200)
  ok('opening a setting from full screen',home() and '#/strategy' in g.url and g.evaluate("[document.getElementById('s-a').value,document.getElementById('s-b').value]")==list(t)); g.go_back(); g.wait_for_timeout(900); ok('one step back is the home page, same place','#/home' in g.url and abs(g.evaluate('scrollY')-y)<3)
  # pinch
  cdp=g.context.new_cdp_session(g); r=g.locator('#h-relief canvas').bounding_box(); cx,cy=r['x']+r['width']/2,r['y']+r['height']/2
  T=lambda ty,d:cdp.send('Input.dispatchTouchEvent',{'type':ty,'touchPoints':[] if d is None else [{'x':cx-d,'y':cy,'id':1},{'x':cx+d,'y':cy,'id':2}]})
  was=g.inner_text('#h-relief .rl-say'); s0=g.locator('#h-relief canvas').screenshot(); T('touchStart',40)
  for d in range(50,140,10): T('touchMove',d); g.wait_for_timeout(20)
  T('touchEnd',None); g.wait_for_timeout(400); ok('pinch zooms the view, not the page',g.locator('#h-relief canvas').screenshot()!=s0 and g.evaluate('visualViewport.scale')==1); ok('pinch picks nothing',g.inner_text('#h-relief .rl-say')==was)
  # slow device
  g=mk(390,844,'home',device_scale_factor=2); g.wait_for_function(ready,arg='#h-relief',timeout=20000); g.evaluate(S); w0=g.evaluate("document.querySelector('#h-relief canvas').width"); g.context.new_cdp_session(g).send('Emulation.setCPUThrottlingRate',{'rate':12}); g.wait_for_timeout(6000); w1=g.evaluate("document.querySelector('#h-relief canvas').width"); ok('a slow device drops to half resolution',w1<=390,(w0,w1))
  b.close()
finally: srv.kill()
print('errs',errs)
