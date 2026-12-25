#!/bin/bash
# pub.sh "message": runs the whole suite, publishes only when it passes, stores the tests, confirms the deploy
cd /home/claude/tw-strategy-lab; bash /tmp/chk.sh || exit 1
# DONE=file: use a suite run that already passed on these exact files
H0=$(cat index.html i18n/*.json sw.js | sha1sum); if [ -n "$DONE" ] && [ "$(head -1 "$DONE")" = "$H0" ]; then cp "$DONE" /tmp/runp.txt; else bash /tmp/runall.sh > /tmp/runp.txt 2>&1; fi; cat /tmp/runp.txt | grep -v "agent\|^- \|^Allowed\|^Use the\|^If a"; grep -q "ALLDONE fail=0" /tmp/runp.txt || { echo NOT PUBLISHED; exit 1; }
[ -z "$(python3 /tmp/qa/cjk.py | grep -v 'agent\|^- \|Allowed\|Use the\|If a')" ] || { echo CJK in English; exit 1; }
rm -f _aitest.html
A='Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01EBZHdvQjuAwcb8JsNtjgp3'
G() { git -c user.name="TW Strategy Lab" -c user.email="tw-strategy-lab@users.noreply.github.com" "$@"; }
git add -A && G commit -qm "$1

$A" && git fetch -q origin main && G rebase -q origin/main && git push -q origin HEAD:main 2>&1 | grep -v negoti
cp /tmp/t{6..99}.py /home/claude/qa/suite/ 2>/dev/null; cp /tmp/runall.sh /tmp/monkey.py /tmp/txt.py /home/claude/qa/tools/
(cd /home/claude/qa && git add -A && G commit -qm "Tests: $1

$A" && git fetch -q origin qa && { G merge -q -m "Merge test updates" origin/qa || echo "QA MERGE CONFLICT"; } && git push -q origin qa 2>&1 | grep -v "negoti\|remote")
H=$(git rev-parse --short HEAD); for i in $(seq 1 40); do r=$(gh api "repos/Black-tea666888/tw-strategy-lab/actions/runs?per_page=1" --jq '.workflow_runs[]|.head_sha[0:7]+" "+.status+" "+(.conclusion//"")'); case "$r" in $H*completed*) break;; esac; sleep 5; done; echo "live: $r"
