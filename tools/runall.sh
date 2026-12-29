# Runs the suite, four tests at a time (tests that share a port run one after another). Prints ALLDONE fail=0 when everything passed.
cd /home/claude/tw-strategy-lab; LAST=80
export PYTHONPATH=/tmp/pw # returning visitor with open settings; t78 covers the folded state
sed "s#https://tsl-ai.nick-lixiang.workers.dev/#https://tsl-ai.example.workers.dev/#" index.html > _aitest.html
python3 - $LAST <<'P'
import subprocess,sys,re,concurrent.futures as cf,threading
L={};fails=[]
def one(i):
    f='/tmp/t%d.py'%i; ports=sorted(set(re.findall(r'\b8[0-9]{3}\b',open(f).read()))); ls=[L.setdefault(x,threading.Lock()) for x in ports]
    for l in ls: l.acquire()
    try:
        for attempt in (1,2):  # one retry: with four browsers at once a fixed wait can be too short
            try: r=subprocess.run(['python3',f],capture_output=True,text=True,timeout=400); out=r.stdout+r.stderr; bad=r.returncode!=0
            except subprocess.TimeoutExpired as e: out='TIMEOUT'; bad=True
            open('/tmp/out_t%d.py.txt'%i,'w').write(out)
            bad=bad or any(x.startswith('errs') and x.strip()!='errs []' for x in out.split('\n')) or '\nBAD' in out
            if not bad: break
            print('retry' if attempt==1 else 'FAIL',f,[x for x in out.split('\n') if x.startswith(('BAD','errs')) or 'Error' in x][-3:],flush=True)
        if bad: fails.append(i)
    finally:
        for l in ls: l.release()
with cf.ThreadPoolExecutor(4) as ex: list(ex.map(one,range(6,int(sys.argv[1])+1)))
print('ALLDONE fail=%d'%(1 if fails else 0),fails or '')
P
rm -f _aitest.html
