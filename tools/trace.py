import subprocess,time,json,collections,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8658'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
J=open('/tmp/iso.py').read().split('J="""')[1].split('"""')[0]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':390,'height':844},is_mobile=True,device_scale_factor=2); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort())
  pg.goto('http://localhost:8658/#/strategy'); pg.wait_for_timeout(2500); cdp=c.new_cdp_session(pg); cdp.send('Emulation.setCPUThrottlingRate',{'rate':6})
  b.start_tracing(page=pg,path='/tmp/tr.json',categories=['devtools.timeline','disabled-by-default-devtools.timeline']); pg.evaluate(J,'s-a'); b.stop_tracing(); b.close()
finally: srv.kill()
T=json.load(open('/tmp/tr.json'))['traceEvents']; tot=collections.Counter(); n=collections.Counter(); mx={}
for e in T:
    if e.get('ph')=='X': tot[e['name']]+=e['dur']; n[e['name']]+=1
    if e['name']=='UpdateLayoutTree' and e.get('ph')=='X': mx.setdefault('el',[]).append(e['args'].get('elementCount'))
for k,v in tot.most_common(16): print('%-28s %7.1f ms/step  x%d'%(k,v/30000,n[k]))
print('style elements per recalc',mx.get('el',[])[:12])
