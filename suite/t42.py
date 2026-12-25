import subprocess,os
os.chdir('/home/claude/tw-strategy-lab'); subprocess.run(['python3','/tmp/extract.py'],check=True)
s=open('/tmp/eng.js').read(); open('/tmp/eng.js','w').write('var t=function(x){return x};\n'+s)
R=lambda *a: subprocess.run(a,capture_output=True,text=True).stdout
[os.remove(f) for f in ('/tmp/js_out.json','/tmp/js3.json') if os.path.exists(f)] # never judge an old run
R('node','/tmp/ver.js'); R('node','/tmp/ver3.js'); errs=[]
if 'different 0 ' not in R('python3','/tmp/ver.py'): errs.append('engine')
v=R('python3','/tmp/ver3.py')
if 'different 0' not in v or v.count('e-15')<3: errs.append('new rules or portfolio')
b=R('node','/tmp/nlt.js')+R('node','/tmp/nlt2.js')
if not os.path.exists('/tmp/nlt.golden'): open('/tmp/nlt.golden','w').write(b)
if b!=open('/tmp/nlt.golden').read(): errs.append('parser readings changed')
print('errs',errs)
