const fs=require('fs');eval(fs.readFileSync('/tmp/eng.js','utf8'));
const f=c=>c.l[0]+(c.l[1]||'')+' '+c.op+' '+c.r[0]+(c.r[1]||0);
`股價低於季線10%買進，站回季線賣出
月線乖離低於-8%買進，高於5%賣出
連續三天下跌買進，連續兩天上漲賣出
連跌5天買進，持有10天賣出
5日跌幅超過8%買進，漲10%賣出，跌5%賣出
單日大跌5%買進，持有20天賣出
RSI低於30買進，20天後賣出
站上月線買進，持有30天賣出，停損8%
KD 低於 20 且連續3天下跌買進，KD 高於 80 賣出
Buy when price is 10% below the 200-day MA, hold for 20 days
Buy when it falls 8% in 5 days, sell when up 10% or down 5%
Buy after 3 consecutive down days, sell after 5 days
buy when RSI below 30, sell when RSI above 60, hold 40 days
站上月線買進，跌破月線賣出
突破20日高點買進，停損5%，停利15%
RSI 跌破 30 買進，停損 8%
均線糾結買進
跌破季線買進，獲利20%賣出`.split('\n').forEach(s=>{const P=nlParse(s),S=nlValid(P);console.log(s,'\n    =>',S?'買['+S.ej+'] '+S.e.map(f).join(' & ')+' | 賣['+S.xj+'] '+S.x.map(f).join(' & ')+(S.stop?' 損'+S.stop:'')+(S.tp?' 利'+S.tp:'')+(S.trail?' 移'+S.trail:'')+(S.hold?' 持有'+S.hold:'')+(P.auto?' (auto'+P.auto+')':'')+(P.skip.length?'   略過: '+P.skip.join(' | '):''):(P&&P.neg?'NEG':null))});
