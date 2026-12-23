# Position sizer: the loss with fees stays within the risk limit and the cost within the account (checked by brute force here); Simplified Chinese has no Traditional characters.
import subprocess,time,json,math,re
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8699'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    print('ok ' if v else 'BAD',n,x)
    if not v: errs.append(n)
def fee(m,side,v):
    if v==0: return 0
    if m=='TW': return max(20,math.floor(v*0.001425))+(math.floor(v*0.003) if side=='sell' else 0)
    if m=='HK': return v*0.001+math.ceil(v*0.001)
    return 0  # US
def best(m,lot,acct,risk,en,sp):
    b=0;q=lot
    while q*en<=acct:
        if q*(en-sp)+fee(m,'buy',q*en)+fee(m,'sell',q*sp)<=acct*risk/100+1e-9 and q*en+fee(m,'buy',q*en)<=acct+1e-9: b=q
        q+=lot
    return b
# market, odd lots, account, risk %, entry, stop
C=[('TW',0,1000000,1,100,95),('TW',1,1000000,1,100,95),('TW',0,1000000,1,100,99.5),('TW',1,1000000,1,100,99.9),('TW',0,100000,1,600,570),('TW',0,100000,50,99.95,90),('TW',1,3000,1,20,15),('TW',1,3000,2,20,15),('US',0,50000,0.5,37.2,33.1),('HK',0,300000,2,18.4,16.9),('HK',0,300000,5,18.4,18.3)]
TRAD=set("並來倉個價內兩則動勢嗎圖執場寬屬帳幾張後從態戶捨損擔擬數於時會條棄樣機檔檢決沒淨漲為無狀獎當盤確稅筆範簡紀紅統綠練總續萬藍號虧規觸計託許評說請變買費資賣躍軌輸這連進遠邊鍵間險離項須預題額類風")
try:
 cn=json.load(open('/home/claude/tw-strategy-lab/i18n/zh-CN.json'))
 bad=[v[:40] for v in cn.values() if TRAD&set(v)]; ok('Simplified Chinese table has no Traditional characters',not bad,bad[:5])
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('zh-TW','zh-CN','en-US'):
    pg=b.new_page(locale=loc,viewport={'width':390,'height':844}); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto('http://localhost:8699/#/sizer'); pg.wait_for_timeout(1800)
    def put(m,odd,a,r,e,s):
      pg.evaluate("([m,o])=>{const a=document.getElementById('sz-mkt'),b=document.getElementById('sz-odd');a.value=m;b.checked=!!o;b.dispatchEvent(new Event('change',{bubbles:true}))}",[m,odd])
      for i,v in (('acct',a),('risk',r),('entry',e),('stop',s)): pg.fill('#sz-'+i,str(v))
      pg.wait_for_timeout(900)
      return [x.replace(',','') for x in pg.eval_on_selector_all('#sz-cards .v','e=>e.map(x=>x.textContent)')],pg.inner_text('#sz-say')
    for c in C if loc=='en-US' else C[:5]:
      v,say=put(*c); lot=1 if c[1] else {'TW':1000,'HK':100,'US':1}[c[0]]; want=best(c[0],lot,*c[2:]); loss=abs(float(re.sub('[^0-9.]','',v[2])))
      wl=want*(c[4]-c[5])+fee(c[0],'buy',want*c[4])+fee(c[0],'sell',want*c[5])
      ok('size '+loc+' '+str(c),int(v[0])==want and abs(loss-wl)<(0.51 if c[0]=="TW" else 0.02) and loss<=c[2]*c[3]/100+.01,(v,want,round(wl,2))); ok('sentence shown',len(say)>8,say)
      if loc=='en-US': ok('no Chinese',not re.search(r'[\u4e00-\u9fff]',pg.inner_text('[data-page=sizer]')))
      else: ok('no English sentence',not re.search('[A-Za-z]{3,} [A-Za-z]{2,}',say))
    for x in ((1000000,1,100,105),(1000000,1,100,100),('',1,100,95),(1000000,0,100,95),(1000000,1,100,'')):
      v,say=put('TW',0,*x); ok('no size for impossible input '+str(x),v==['—']*3 and len(say)>5,(v,say))
    ok('fits the phone',pg.evaluate('document.documentElement.scrollWidth')<=390); pg.close()
  b.close()
finally: srv.kill()
print('errs',errs)
