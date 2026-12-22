const fs=require('fs');eval(fs.readFileSync('/tmp/eng.js','utf8'));const out=[];
for(const s of ['SIMIDX','SIM2001','SIM2005','SIM0056']){const d=JSON.parse(fs.readFileSync('data/prices/'+s+'.json'));
 [[20,60,8,0,0],[5,20,0,10,6],[10,30,4,0,5]].forEach(q=>{const S={e:[{l:['sma',q[0]],op:'xa',r:['sma',q[1]]}],x:[{l:['sma',q[0]],op:'xb',r:['sma',q[1]]}],ej:'and',xj:'or'};const sg=bdSignals(S,d.close,d),r=runSingle(d.close,sg,{stop:q[2]/100,tp:q[3]/100,trail:q[4]/100,cost:DEFAULT_COST,open:d.open});out.push({s,q,sg,total:r.eq[r.eq.length-1]-1,n:r.list.length,list:r.list,close:runSingle(d.close,sg,{stop:q[2]/100,tp:q[3]/100,trail:q[4]/100,cost:DEFAULT_COST}).eq.pop()-1})})}
fs.writeFileSync('/tmp/js2.json',JSON.stringify(out));
