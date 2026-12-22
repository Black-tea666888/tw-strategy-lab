const fs=require('fs');eval(fs.readFileSync('/tmp/eng.js','utf8'));
const f=c=>c.l[0]+(c.l[1]||'')+' '+c.op+' '+c.r[0]+(c.r[1]||0);
`收盤價跌破月線賣出，站上月線買進
月線向上穿越季線時買進，跌破季線時賣出
股價低於季線10%買進，回到季線賣出
連續三天上漲買進，連續兩天下跌賣出
跌5%買進，漲10%賣出
RSI低於30且站上5日線買進，RSI高於70賣出
RSI 14 低於 30 買進
RSI(5)小於20買，大於80賣
KD在20以下黃金交叉買進，80以上死亡交叉賣出
MACD柱狀體翻正買進，翻負賣出
MACD 大於 0 買進，小於 0 賣出
突破布林上軌買進，跌破中軌賣出
創60日新高買進，創20日新低賣出
突破20日高點買進，停損5%，停利15%
站上年線買進，跌破年線賣出，移動停損10%
5日線站上10日線買進，5日線跌破10日線賣出
外資連買三天買進
本益比低於10買進
每月1號買進
成交量大於5日均量2倍且收紅買進，跌破10日線賣出
跌破月線或虧損5%賣出，站上月線買進
均線黃金交叉買進
20MA大於60MA買進，20MA小於60MA賣出
不要在月線之下買進，站上季線買進
買進後持有20天賣出，RSI低於30買進
Buy when price is 10% below the 200-day MA, sell when it returns to the average
Buy when RSI is below 30 for 3 days
Buy when the 10 EMA crosses above the 30 EMA, sell when it crosses below
Buy on Monday, sell on Friday
Sell when close drops under the 20 day moving average, buy when it goes above the 50 day moving average
buy at 50 day high, exit at 25 day low
Buy if MACD crosses above signal, stop loss 7%
Buy when price closes above the upper Bollinger band and volume is twice average
buy when 5 day ma > 20 day ma and rsi > 50, sell when rsi < 45`.split('\n').forEach(s=>{const P=nlParse(s),S=nlValid(P);console.log(s,'\n    =>',S?'買['+S.ej+'] '+S.e.map(f).join(' & ')+' | 賣['+S.xj+'] '+S.x.map(f).join(' & ')+(S.stop?' 損'+S.stop:'')+(S.tp?' 利'+S.tp:'')+(S.trail?' 移'+S.trail:'')+(P.auto?' (auto'+P.auto+')':'')+(P.skip.length?'   略過: '+P.skip.join(' | '):''):(P&&P.neg?'NEG':null))});
