# Everyday sentences are read as meant, and what cannot be tested says why.
import subprocess,time
from playwright.sync_api import sync_playwright
srv=subprocess.Popen(['python3','-m','http.server','8607'],cwd='/home/claude/tw-strategy-lab',stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);time.sleep(.8)
errs=[]
A='''跌破季線停損，突破 60 日高點買進|買進 收盤 向上穿越 最近 60 日最高收盤 賣出 收盤 向下穿越 60 日均線
KD 低檔黃金交叉買進，高檔死亡交叉賣出|K 值 (9) 低於 30;K 值 (9) 高於 70
MACD 翻紅買進，翻綠賣出|MACD 線 向上穿越 MACD 訊號線 賣出 MACD 線 向下穿越 MACD 訊號線
均線多頭排列買進，空頭排列賣出|5 日均線 高於 20 日均線 且 20 日均線 高於 60 日均線;5 日均線 低於 20 日均線 且 20 日均線 低於 60 日均線
週線大於月線大於季線買進，股價跌破月線賣出|5 日均線 高於 20 日均線 且 20 日均線 高於 60 日均線
創新高買進，回檔 10% 賣出|最近 60 日最高收盤;移動停損 10%
爆量上漲買進，跌破十日線賣出|高於 2 且 1 日漲跌幅（%） 高於 0
抱一個月就賣，RSI 低於 30 買進|持有 20 個交易日後
股價跌破 100 元買進，漲到 120 元賣出|收盤 向下穿越 100;收盤 大於等於 120
布林下軌買進，布林上軌賣出|收盤 低於 布林下軌;收盤 高於 布林上軌
月線上揚買進，跌破賣出|20 日漲跌幅（%） 高於 0;收盤 向下穿越 20 日均線
股價創 52 週新高買進，跌破 50 日均線賣出|最近 250 日最高收盤
股價站上所有均線買進，跌破月線賣出|收盤 高於 5 日均線 且 收盤 高於 20 日均線 且 收盤 高於 60 日均線
兩週內跌 10% 買進，持有三個月|10 日漲跌幅（%） 小於等於 -10;持有 60 個交易日後
Buy when price crosses above the 20-day average, sell if it pulls back 10%|收盤 向上穿越 20 日均線;移動停損 10%
Buy on high volume breakouts of the 20-day high, trailing stop 8%|高於 1.5 且 收盤 向上穿越 最近 20 日最高收盤
外資買超就買，賣超就賣|!沒有「外資」的資料
定期定額每月買進|!定期定額
跌很多就買，漲回來就賣|!要寫清楚跌多少'''
try:
 with sync_playwright() as p:
  b=p.chromium.launch(); c=b.new_context(locale='zh-TW',viewport={'width':1280,'height':900},reduced_motion='reduce'); pg=c.new_page(); pg.route('**/gstatic.com/**',lambda r:r.abort()); pg.on('pageerror',lambda e:errs.append(str(e))); pg.goto('http://localhost:8607/#/builder'); pg.wait_for_timeout(1800)
  for l in A.split('\n'):
   q,w=l.split('|'); pg.fill('#nl-in',''); pg.fill('#nl-in',q); pg.wait_for_timeout(450); g=' '.join(pg.inner_text('#nl-live').replace('買進','買進 ').replace('賣出','賣出 ').split()); W=w.lstrip('!').split(';')
   v=all(' '.join(x.split()) in g for x in W) and '沒有用到' not in g
   print('ok ' if v else 'BAD',q,'' if v else g)
   if not v: errs.append(q)
  b.close()
finally: srv.kill()
print('errs',errs)
