cd /home/claude/tw-strategy-lab; python3 -c "
import re
s=open('index.html').read();open('/tmp/x.js','w').write(max(re.findall(r'<script>(.*?)</script>',s,re.S),key=len))" && node --check /tmp/x.js && echo syntax ok
