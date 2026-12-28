#!/bin/bash
# Puts the suite where its scripts expect it. The site must be cloned at /home/claude/tw-strategy-lab.
cd "$(dirname "$0")" && mkdir -p /tmp/qa && cp -r suite/*.py tools/* /tmp/ && cp tools/cjk.py /tmp/qa/
python3 -c "import playwright, PIL" 2>/dev/null || pip install --break-system-packages -q playwright pillow
python3 - <<'P' || python3 -m playwright install chromium
from playwright.sync_api import sync_playwright
with sync_playwright() as p: p.chromium.launch().close()
P
python3 /tmp/fixtures.py
echo installed
