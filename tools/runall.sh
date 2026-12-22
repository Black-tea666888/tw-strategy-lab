cd /home/claude/tw-strategy-lab; fail=0
one(){ timeout 300 python3 $1 >/tmp/out_$(basename $1).txt 2>&1 || { echo "FAIL $1"; grep -v "agent-proxy\|^- \|Allowed\|Use the Read" /tmp/out_$(basename $1).txt | tail -5; return 1; }; if grep "^errs" /tmp/out_$(basename $1).txt | grep -qv "^errs \[\]"; then echo "ERRS $1"; grep "^errs" /tmp/out_$(basename $1).txt; return 1; fi; }
sed "s#https://tsl-ai.nick-lixiang.workers.dev/#https://tsl-ai.example.workers.dev/#" index.html > _aitest.html
for i in $(seq 6 46); do one /tmp/t$i.py || fail=1; done
rm -f _aitest.html; echo "ALLDONE fail=$fail"
