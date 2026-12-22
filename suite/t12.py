import re,http.server,threading,functools,json
from playwright.sync_api import sync_playwright
http.server.SimpleHTTPRequestHandler.log_message=lambda *a:None
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='/home/claude/tw-strategy-lab')
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8775),H); threading.Thread(target=srv.serve_forever,daemon=True).start()
MOCK_APP="""window.REMOTE = window.REMOTE || {}; window.firebase = { initializeApp: function(){},
 firestore: function(){ return { collection: function(c){ return { doc: function(id){ return {
   get: function(){ var d = (JSON.parse(localStorage.getItem('__remote')||'{}'))[id]; return Promise.resolve({ exists: !!d, data: function(){ return d; } }); },
   set: function(v){ var all = JSON.parse(localStorage.getItem('__remote')||'{}'); all[id]=v; localStorage.setItem('__remote', JSON.stringify(all)); window.__pushes=(window.__pushes||0)+1; return Promise.resolve(); } }; } }; } }; } };
 var cb=null; firebase.auth = function(){ return { onAuthStateChanged: function(f){ cb=f; setTimeout(function(){ f(localStorage.getItem('__signed') ? {uid:'u1',displayName:'Test'} : null); },50); },
   signInWithPopup: function(){ localStorage.setItem('__signed','1'); cb({uid:'u1',displayName:'Test'}); return Promise.resolve(); }, signOut: function(){ localStorage.removeItem('__signed'); cb(null); } }; };
 firebase.auth.GoogleAuthProvider = function(){};"""
errs=[]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--no-sandbox']); ctx=b.new_context(viewport={'width':1440,'height':900}); pg=ctx.new_page()
    pg.on('pageerror',lambda e: errs.append(str(e)))
    def route(r):
        u=r.request.url
        r.fulfill(body=MOCK_APP if 'app-compat' in u else '/* mock */', content_type='application/javascript')
    ctx.route('https://www.gstatic.com/**', route)
    base='http://127.0.0.1:8775/index.html'
    # alerts: inject an old alert that should fire
    pg.goto(base+'#/markets'); pg.wait_for_timeout(1200)
    pg.evaluate("localStorage.setItem('twlab-alerts', JSON.stringify({list:[{id:1,sym:'2330.TW',type:'above',val:1,date:'2026-01-01'},{id:2,sym:'AAPL',type:'below',val:1,date:'2026-01-01'}],hit:[],seq:3}))")
    pg.reload(); pg.wait_for_timeout(1500)
    print('badge',pg.inner_text('#al-badge'), pg.evaluate("document.getElementById('al-badge').className"))
    pg.goto(base+'#/alerts'); pg.wait_for_timeout(600)
    print('hit rows',pg.locator('#al-hit tbody tr').count(),'active',pg.locator('#al-list tbody tr').count())
    pg.fill('#al-val','5000'); pg.click('#al-add'); pg.wait_for_timeout(200); print(pg.inner_text('#al-msg'),'active',pg.locator('#al-list tbody tr').count())
    # sign in and sync
    print('acct',pg.inner_text('#acct-btn')); pg.click('#acct-btn'); pg.wait_for_timeout(5000)
    print('acct after',pg.inner_text('#acct-btn'),'pushes',pg.evaluate('window.__pushes||0'))
    remote=json.loads(pg.evaluate("localStorage.getItem('__remote')") or '{}'); print('remote keys',list(remote.get('u1',{}).get('data',{}).keys()))
    # simulate second device: clear local data, keep remote + signed flag, reload -> should restore
    pg.evaluate("sessionStorage.clear()"); pg.evaluate("['twlab-watch','twlab-paper-v2','twlab-builder','twlab-learn','twlab-alerts','twlab-challenge-v2'].forEach(function(k){localStorage.removeItem(k)})")
    pg.reload(); pg.wait_for_timeout(3000)
    print('restored alerts',pg.evaluate("JSON.parse(localStorage.getItem('twlab-alerts')).list.length"))
    print('errors',errs); b.close()
srv.shutdown()
