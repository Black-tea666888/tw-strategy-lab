const fs=require('fs'); const src=fs.readFileSync('/home/claude/tw-strategy-lab/index.html','utf8');
const cut=(a,b)=>{const i=src.indexOf(a);return src.slice(i,src.indexOf(b,i))};
const code=cut('  // ---------- SIMULATED TRADING SESSION ----------','  // ----- screen -----'), fee=cut('  function isEtf(sym)','  // Backtest costs'), fees=cut('  function fees(mkt','  function lotOf'), mul=cut('function mulberry32(a)','\nfunction ');
const REAL={list:[],data:{}}; for(const s of JSON.parse(fs.readFileSync('data/index.json')).symbols){REAL.list.push(s);REAL.data[s.symbol]=JSON.parse(fs.readFileSync(s.file))}
const F=new Function('REAL',`let PT;const toasts=[];const toast=(m)=>toasts.push(m),t=(s,o)=>s,ptSave=()=>{},renderPaper=()=>{},document={hidden:true},$=()=>({offsetWidth:0});
const ccyOf=s=>'TWD',mktOf=s=>REAL.list.find(r=>r.symbol===s).market,lastOf=s=>{const d=REAL.data[s];return{px:d.close[d.close.length-1],date:d.dates[d.dates.length-1]}};
${mul}\n${fee}\n${fees}\n${code}
return {FL,FL_END,FL_CONT,flPath,flStart,flStep,flSt,flPlace,flBook,flLimits,flRef,tickOf,flPx,realTradable,above,below,set:x=>PT=x,get:()=>PT,FL_:FL}`)(REAL);
const tradable=REAL.list.filter(x=>x.market!=='FUT'&&x.market!=='IDX').map(x=>x.symbol); let bad=[],say=(n,v,x)=>{console.log(v?'ok ':'BAD',n,x===undefined?'':x);if(!v)bad.push(n)};
const fresh=seed=>{F.set({cash:{TWD:5e6},pos:{},open:[],fills:[],seq:1});F.flStart();const P=F.get();P.floor.seed=seed;P.floor.step=-1;P.floor.ref={};F.FL.key='';P.open=[];F.flStep();return P};
// 1. days look like the history they come from
let onTick=true,inLim=true,spread=true,lim=0,days=0,ratios=[],gapw=0;
for(const s of tradable){const c=REAL.data[s].close,n=c.length;let h=0;for(let k=n-60;k<n;k++)h+=Math.log(c[k]/c[k-1])**2;h=Math.sqrt(h/60);let q=0,N=250;
 for(let d=0;d<N;d++){fresh(d*7919+13);const P=F.flPath(s),L=F.flLimits(s),r=F.flRef(s);q+=Math.log(P.p[F.FL_END]/r)**2;days++;let hit=false;
  if(d<25)for(let k=0;k<=F.FL_END;k++){const p=P.p[k],tk=F.tickOf(p,s);if(Math.abs(p/tk-Math.round(p/tk))>1e-4)onTick=false;if(p>L.up+1e-9||p<L.dn-1e-9)inLim=false;if(k<=F.FL_CONT&&p!==P.b[k]&&Math.abs(p-F.above(P.b[k],s))>1e-9)spread=false}
  if(P.p[F.FL_END]>=L.up-1e-9||P.p[F.FL_END]<=L.dn+1e-9)lim++}
 ratios.push(+(Math.sqrt(q/N)/h).toFixed(2))}
say('every price sits on a legal step',onTick); say('never outside the daily limits',inLim); say('trades happen only at the bid or the offer',spread); say('daily moves match each stock\'s own history (ratio near 1)',ratios.every(x=>x>.75&&x<1.3),ratios.join(' ')); say('closing at a limit is rare',lim/days<.03,(lim/days*100).toFixed(2)+'%');
let okstep=true;for(const s of tradable)for(let p of [9.99,10,49.95,50,99.9,100,499.5,500,999,1000]){if(Math.abs(F.below(F.above(p,s),s)-p)>1e-9)okstep=false}say('one step up then down returns to the same price',okstep);
// 2. random trading, books re-added from scratch
let R=(a=>()=>((a=Math.imul(a^a>>>15,1|a),a^=a+Math.imul(a^a>>>7,61|a),(a^a>>>14)>>>0)/4294967296))(77),orders=0,part=0,limWorse=0,rested=0;
for(let run=0;run<60;run++){const P=fresh(1000+run),log={};let end=0;
 for(let day=0;day<2;day++){while(F.flSt()!=='closed'){F.flStep();
  if(R()<.006){const s=tradable[Math.floor(R()*tradable.length)],buy=R()<.6||!P.pos[s],held=P.pos[s]?P.pos[s].qty-P.open.filter(o=>o.sym===s&&o.side==='sell').reduce((a,o)=>a+o.qty,0):0,px=F.flPx(s),mk=R()<.4,L=F.flLimits(s);let q=buy?[37,500,1000,3000,20000,60000,90000][Math.floor(R()*7)]:Math.min(held,[37,1000,5000,30000][Math.floor(R()*4)]);if(q<=0||(buy&&q*px>P.cash.TWD*.9))continue;
   let l=px;for(let z=0;z<Math.floor(R()*6);z++)l=buy?F.below(l,s):F.above(l,s);l=Math.max(L.dn,Math.min(L.up,l));const o={id:P.seq++,sym:s,side:buy?'buy':'sell',qty:q,type:mk?'mkt':'lmt',lmt:l};log[o.id]={o,l,q};orders++;F.flPlace(o);if(o.qty)rested++}
  for(const o of P.open)if(o.done&&o.qty&&!o.cnt){o.cnt=1;part++}}
  if(day===0){F.flStart();}}
 let cash=5e6,qty={};for(const f of P.fills){const v=f.px*f.qty,etf=/^SIM00\d\d/.test(f.sym),val=v,c=Math.max(20,Math.floor(val*.001425+1e-7)),tx=f.side==='sell'?Math.floor(val*(etf?.001:.003)+1e-7):0;if(Math.abs(c+tx-f.fee)>1.01)say('fee',false,[f,c+tx]);cash+=f.side==='sell'?v-f.fee:-v-f.fee;qty[f.sym]=(qty[f.sym]||0)+(f.side==='sell'?-f.qty:f.qty);const g=log[f.id];if(f.qty>g.q)say('overfilled',false,f);if(g.o.type==='lmt'&&(f.side==='buy'?f.px>g.l+1e-6:f.px<g.l-1e-6))limWorse++}
 if(Math.abs(cash-P.cash.TWD)>.01)say('cash run '+run,false,[cash,P.cash.TWD]);for(const s in qty)if(qty[s]!==((P.pos[s]||{qty:0}).qty))say('shares run '+run,false,[s,qty[s]]);
 const cost=Object.values(P.pos).reduce((a,x)=>a+x.cost,0),pnl=P.fills.reduce((a,f)=>a+(f.pnl||0),0);if(Math.abs(5e6+pnl-cost-P.cash.TWD)>.01)say('profit run '+run,false,[5e6+pnl-cost,P.cash.TWD]);if(P.open.some(o=>o.rod))say('left over after close',false)}
say('cash, shares and profit add up over '+orders+' orders',!bad.length); say('a limit is never filled at a worse price',limWorse===0); say('some orders wait and some fill in parts',rested>50&&part>5,[rested,part]);
// 3. queue: a resting bid at the best price does not fill on the first small trade
{let early=0,fill=0,tot=0;for(let z=0;z<200;z++){const P=fresh(5000+z);for(let i=0;i<300;i++)F.flStep();const s='SIM2001',b=F.flBook(s).bid[0];const o={id:1,sym:s,side:'buy',qty:1000,type:'lmt',lmt:b.p};F.flPlace(o);const st=P.floor.step,q=o.q;let seen=0;while(P.open.length&&F.flSt()!=='closed'){F.flStep();const T=F.flPath(s),k=P.floor.step;if(Math.abs(T.p[k]-b.p)<1e-9)seen+=T.v[k];if(o.done&&T.p[k]===b.p&&T.b[k]===b.p&&seen<=q)early++}tot++;if(o.done)fill++}say('shares queued first are served first',early===0);say('a bid at the best price usually, not always, fills',fill/tot>.6&&fill/tot<1,fill+'/'+tot)}
console.log(bad.length?'NODE BAD '+bad:'NODE OK');process.exit(bad.length?1:0);
