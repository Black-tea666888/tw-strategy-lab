import subprocess,time,sys
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8606'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
Q=[x.rstrip('\n') for x in open('/tmp/say.txt') if x.strip()]
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale=sys.argv[1] if len(sys.argv)>1 else 'zh-TW',viewport={'width':1280,'height':900},reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.route('**/*.workers.dev/**',lambda r:r.abort()); pg.goto('http://localhost:8606/#/builder'); pg.wait_for_timeout(1800)
  for q in Q:
   pg.fill('#nl-in',''); pg.fill('#nl-in',q); pg.wait_for_timeout(330); print('▶',q,'\n   ',pg.inner_text('#nl-live').replace('\n',' ')[:330])
finally: srv.kill()
