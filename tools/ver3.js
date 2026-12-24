const fs=require('fs');eval(fs.readFileSync('/tmp/eng.js','utf8'));const out=[],pf=[];const v=x=>['value',x];
const mk=(e,x,o)=>Object.assign({e,x,ej:'and',xj:'or',stop:0,tp:0,trail:0,hold:0,fill:'close'},o||{});
const rules=[mk([{l:['bias',60],op:'lt',r:v(-6)}],[{l:['close',0],op:'xa',r:['sma',60]}]),mk([{l:['streak',0],op:'le',r:v(-3)}],[],{hold:10}),mk([{l:['chg',5],op:'le',r:v(-5)}],[],{tp:8,stop:5}),mk([{l:['rsi',14],op:'lt',r:v(35)}],[{l:['streak',0],op:'ge',r:v(4)}],{hold:25,stop:7}),mk([{l:['streak',0],op:'ge',r:v(3)}],[],{trail:6,fill:'open'}),mk([{l:['close',0],op:'xa',r:['sma',20]}],[],{tp:12,fill:'open',stop:4})];
const D={};for(const s of ['SIMIDX','SIM2001','SIM2005','SIM2009','SIM0056'])D[s]=JSON.parse(fs.readFileSync('data/prices/'+s+'.json'));
for(const s in D)rules.forEach((S,i)=>{const d=D[s],r=runSingle(d.close,bdSignals(S,d.close,d),bdOpt(S,{id:s,prices:d.close,data:d}));out.push({s,i,S,total:r.eq[r.eq.length-1]-1,list:r.list.map(t=>[t.entryDay,t.exitDay]),held:bdHeld(S,d.close,d),h0:r.held})});
const as=['SIM2001','SIM2005','SIM2009','SIM0056'].map(s=>({id:s,prices:D[s].close}));
for(const o of [{weighting:'equal',rebalance:21,maxW:.4},{weighting:'invvol',rebalance:63,maxW:.5},{weighting:'equal',rebalance:0,maxW:1}]){o.cost=DEFAULT_COST;const sg=as.map(a=>signals('sma',a.prices,20,60)),r=runPortfolio(as,sg,o);pf.push({o,sg,eq:r.eq,rets:r.rets})}
fs.writeFileSync('/tmp/js3.json',JSON.stringify({out,pf}));
