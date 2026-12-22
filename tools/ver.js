const fs=require('fs');eval(fs.readFileSync('/tmp/eng.js','utf8'));
const out=[];const R=(e,x,o={})=>Object.assign({e,x,ej:'and',xj:'or',stop:0,tp:0,trail:0},o);
const rules=[R([{l:['sma',20],op:'xa',r:['sma',60]}],[{l:['sma',20],op:'xb',r:['sma',60]}],{stop:8}),
R([{l:['rsi',14],op:'xb',r:['value',35]}],[{l:['rsi',14],op:'xa',r:['value',60]}],{tp:12,trail:7}),
R([{l:['k',9],op:'xa',r:['d',9]}],[{l:['k',9],op:'xb',r:['d',9]}]),
R([{l:['close',0],op:'xa',r:['hi',20]},{l:['vratio',20],op:'gt',r:['value',1.1]}],[{l:['close',0],op:'xb',r:['lo',10]}]),
R([{l:['macd',0],op:'xa',r:['macds',0]},{l:['close',0],op:'gt',r:['ema',50]}],[{l:['macd',0],op:'xb',r:['macds',0]}],{stop:5}),
R([{l:['close',0],op:'lt',r:['bbl',20]}],[{l:['close',0],op:'xa',r:['sma',20]}],{stop:6,tp:10})];
for(const s of ['SIMIDX','SIM2001','SIM2005','SIM0056']){const d=JSON.parse(fs.readFileSync('data/prices/'+s+'.json'));
 rules.forEach((S,i)=>{const sg=bdSignals(S,d.close,d),r=runSingle(d.close,sg,{stop:S.stop/100,tp:S.tp/100,trail:S.trail/100,cost:DEFAULT_COST}),m=metricsOf(d.close,r);out.push({s,i,S,total:m.total,sharpe:m.sharpe,mdd:m.mdd,trades:m.trades,sortino:m.sortino,win:m.winRate})})}
fs.writeFileSync('/tmp/js_out.json',JSON.stringify(out));
