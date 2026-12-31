# World markets clock: exchange holidays and short days of 2027. Expected answers are worked out here minute by minute with Python's own time zones.
import subprocess,time,re,datetime as D
from zoneinfo import ZoneInfo as Z
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8642'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
def ok(n,v,x=''):
    if not v: errs.append(n)
    print('ok ' if v else 'BAD',n,x)
Y=2027
def easter(y):
    a=y%19;b,c=divmod(y,100);d,e=divmod(b,4);g=(8*b+13)//25;h=(19*a+b-d-g+15)%30;i,k=divmod(c,4);l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;r=h+l-7*m+114
    return D.date(y,r//31,r%31+1)
def nth(m,wd,n):
    L=[D.date(Y,m,d) for d in range(1,29+3) if d<=(D.date(Y+m//12,m%12+1,1)-D.timedelta(1)).day and D.date(Y,m,d).weekday()==wd]; return L[n]
def span(*a):
    o=set()
    for x in a:
        p=[D.date(Y,*map(int,q.split('/'))) for q in x.split('-')]; d=p[0]
        while d<=p[-1]: o.add(d); d+=D.timedelta(1)
    return o
E=easter(Y); GF,EM=E-D.timedelta(2),E+D.timedelta(1)
OFF={'TWSE':span('1/1','2/2-2/10','3/1','4/5-4/6','4/30','6/9','9/15','9/28','10/11','10/25','12/24','12/31'),
 'JPX':span('1/1','2/11','2/23','3/22','4/29','5/3-5/5','8/11','9/23','11/3','11/23','12/31')|{nth(1,0,1),nth(7,0,2),nth(9,0,2),nth(10,0,1)},
 'HKEX':span('1/1','2/8-2/9','4/5','5/13','6/9','7/1','9/16','10/1','10/8','12/27')|{GF,EM},
 'SSE':span('1/1','2/5-2/12','4/5','5/3-5/5','6/9','9/15','10/1-10/7'),
 'KRX':span('1/1','2/8-2/9','3/1','5/3','5/5','5/13','7/19','8/16','9/14-9/16','10/4','10/11','12/27','12/31'),
 'LSE':span('1/1','12/27-12/28')|{GF,EM,nth(5,0,0),nth(5,0,-1),nth(8,0,-1)},
 'XETRA':span('1/1','12/24','12/31')|{GF,EM},
 'NYSE':span('1/1','6/18','7/5','12/24')|{nth(1,0,2),nth(2,0,2),GF,nth(5,0,-1),nth(9,0,0),nth(11,3,3)}}
hm=lambda s:[tuple(int(x[:2])*60+int(x[2:]) for x in p.split('-')) for p in s.split()]
REG={'TWSE':('Asia/Taipei','0900-1330'),'JPX':('Asia/Tokyo','0900-1130 1230-1530'),'HKEX':('Asia/Hong_Kong','0930-1200 1300-1600'),'SSE':('Asia/Shanghai','0930-1130 1300-1500'),'KRX':('Asia/Seoul','0900-1530'),'LSE':('Europe/London','0800-1630'),'XETRA':('Europe/Berlin','0900-1730'),'NYSE':('America/New_York','0930-1600')}
ODD={('HKEX',2,5):'0930-1200',('HKEX',12,24):'0930-1200',('HKEX',12,31):'0930-1200',('KRX',1,4):'1000-1530',('LSE',12,24):'0800-1230',('LSE',12,31):'0800-1230',('XETRA',12,30):'0900-1400',('NYSE',11,26):'0930-1300'}
def sess(m,d):
    if d.weekday()>4: return []
    if d.year==Y:
        if d in OFF[m]: return None
        if (m,d.month,d.day) in ODD: return hm(ODD[m,d.month,d.day])
    return hm(REG[m][1])
def want(m,u):
    l=u.astimezone(Z(REG[m][0])); c=l.hour*60+l.minute; s=sess(m,l.date())
    for i,(a,b) in enumerate(s or []):
        if a<=c<b: return 'open',b-c
    st='off' if s is None else 'lunch' if len(s)>1 and s[0][1]<=c<s[1][0] else 'closed'
    for d in range(30):
        for a,b in sess(m,l.date()+D.timedelta(d)) or []:
            if d*1440+a>c: return st,d*1440+a-c
def dur(n,en):
    h,m=divmod(n,60); d,r=divmod(h,24)
    if d: return (f'{d} d {r} h' if r else f'{d} d') if en else (f'{d} 天 {r} 小时' if r else f'{d} 天')
    return None
U=lambda *a:D.datetime(*a,tzinfo=D.timezone.utc)
T=[U(2027,1,1,2),U(2027,1,1,15),U(2027,1,4,0,30),U(2027,1,4,3),U(2027,2,1,6),U(2027,2,2,2),U(2027,2,5,4,30),U(2027,2,10,3),U(2027,2,11,2),U(2027,3,26,14),U(2027,7,5,15),U(2027,9,15,3),U(2027,11,26,17),U(2027,11,26,19),U(2027,12,24,13),U(2027,12,30,13,30),U(2027,12,31,3),U(2026,12,31,14),U(2027,6,16,3)]
t0=U(2027,1,1,3); T+=[t0+D.timedelta(hours=101*k) for k in range(86)]
READ="[...document.querySelectorAll('#mkt-pop .mrow')].map(r=>[r.dataset.m,r.className,r.querySelector('.mt span').textContent])"
try:
 with sync_playwright() as p:
  b=p.chromium.launch()
  for loc in ('en-US','zh-CN','zh-TW'):
   c=b.new_context(locale=loc,viewport={'width':390,'height':844},is_mobile=True,has_touch=True); g=c.new_page(); g.route('**/gstatic.com/**',lambda r:r.abort()); g.on('pageerror',lambda e:errs.append(str(e)))
   g.clock.set_fixed_time(T[0]); g.goto('http://localhost:8642/#/home'); g.wait_for_timeout(2500)
   chip=g.text_content('#clock-tz'); ok(loc+' header says holiday on 1 January',{'en-US':'Taiwan closed for holiday','zh-CN':'台股 今日休市','zh-TW':'台股 今日休市'}[loc]==chip,chip)
   bad=[];seen=set()
   for u in T if loc=='en-US' else T[:19]:
    g.clock.set_fixed_time(u); g.evaluate("document.getElementById('mkt').click()")
    if not g.is_visible('#mkt-pop'): g.evaluate("document.getElementById('mkt').click()")
    for m,cl,tx in g.evaluate(READ):
     st,n=want(m,u); seen.add(st); x=dur(n,loc=='en-US'); got=cl.split()[1]
     if loc=='en-US' and not x: h,mm=divmod(n,60); x=f'{h} h {mm} min' if h else f'{mm} min'
     word={'en-US':{'open':'Open','off':'Holiday','lunch':'Lunch break','closed':'Closed'}}.get(loc,{}).get(st,'')
     if got!=st or (loc!='zh-TW' and x and not re.search(r'(^|\D)'+re.escape(x)+r'($|\D)',tx)) or not tx.startswith(word): bad.append((str(u),m,st,x,cl,tx))
     if (loc=='en-US' and re.search('[\u4e00-\u9fff]',tx)) or (loc!='en-US' and re.search('[A-Za-z]{2}',tx)): bad.append(('language',tx))
   ok(loc+' every market at every moment',not bad,bad[:4]); ok(loc+' all four states met',seen=={'open','lunch','closed','off'},seen)
   f=g.text_content('#mkt-pop .mfoot'); ok(loc+' note names the year and the limits','2027' in f and bool(re.search('Korea|韩国|韓國',f)),f)
   r=g.evaluate("(()=>{const r=document.getElementById('mkt-pop').getBoundingClientRect();return [r.left,r.right,innerWidth,[...document.querySelectorAll('#mkt-pop .mrow')].every(e=>e.scrollWidth<=e.clientWidth+1)]})()"); ok(loc+' fits the phone',r[0]>=0 and r[1]<=r[2] and r[3],r)
   g.clock.set_fixed_time(U(2028,1,5,3)); g.evaluate("document.getElementById('mkt').click()")
   if not g.is_visible('#mkt-pop'): g.evaluate("document.getElementById('mkt').click()")
   f=g.text_content('#mkt-pop .mfoot'); ok(loc+' after 2027 it says holidays are missing','2027' not in f,f)
   c.close()
  b.close()
finally: srv.kill()
print('errs',errs)
