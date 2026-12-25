import re
h=open('/home/claude/tw-strategy-lab/index.html',encoding='utf-8').read()
def fn(n):
    m=re.search(r'\n\s*function '+n+r'\(',h); i=m.start(); j=h.index('{',i); d=0;k=j;st=None
    while True:
        ch=h[k]
        if st:
            if ch=='\\': k+=1
            elif ch==st: st=None
        elif ch in '\'"': st=ch
        elif h[k:k+2]=='//' : k=h.index('\n',k)
        elif ch=='/' and re.search(r'[(,=:!&|?{;]\s*$|return\s*$',h[max(0,k-8):k]):
            k+=1; cl=False
            while h[k]!='/' or cl:
                if h[k]=='\\': k+=1
                elif h[k]=='[': cl=True
                elif h[k]==']': cl=False
                k+=1
        elif ch=='{': d+=1
        elif ch=='}':
            d-=1
            if d==0: return h[i:k+1]
        k+=1
names='smaArr emaArr stdArr rsiArr signals costRates closeTrade runSingle metricsCore metricsOf rebase indSeries condAt bdSignals bdOk isEtf costOf bdOpt bdHeld runPortfolio'.split()
i=h.index('  // ---------- ONE-SENTENCE STRATEGY'); j=h.index('  function nlAI(')
ind=re.search(r'var IND = \[.*?\]\];',h,re.S).group(0)
open('/tmp/eng.js','w').write('var bdCache={},BD_DATA=null,DEFAULT_COST={comm:0.001425,tax:0.003,slip:0.0005};var AI_ENDPOINT=null;\n'+ind+'\n'+'\n'.join(fn(n) for n in names)+'\n'+h[i:j])
