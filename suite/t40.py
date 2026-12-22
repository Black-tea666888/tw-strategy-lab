import subprocess,sys
o=subprocess.run(['python3','/tmp/imp.py'],capture_output=True,text=True,timeout=200).stdout
bad=[]
for n,bh in [(200,'33.4%'),(750,'106.3%'),(1000,'123.3%')]:
    seg=o.split('%d import:'%n)[1].split(' import:')[0]
    if bh+' Buy' not in seg or 'your imported data' not in seg or 'SIM-01' in seg: bad.append(n)
print('errs',bad); sys.exit(bool(bad))
