"""Collect daily snapshots from the Taiwan Stock Exchange OpenAPI.

Source: https://openapi.twse.com.tw (datasets published on data.gov.tw under the
Open Government Data License, version 1.0, https://data.gov.tw/license).
The site does not display this archive yet; it accumulates history for later use.
"""
import json
import pathlib
import sys
from datetime import datetime, timezone, timedelta
from urllib.request import Request, urlopen

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "twse-open"
BASE = "https://openapi.twse.com.tw/v1"
ENDPOINTS = {
    "stock_day_all": "/exchangeReport/STOCK_DAY_ALL",
    "taiex_hist": "/indicesReport/MI_5MINS_HIST",
    "market_summary": "/exchangeReport/FMTQIK",
}


def get(path):
    req = Request(BASE + path, headers={"User-Agent": "tw-strategy-lab", "Accept": "application/json"})
    with urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def data_date(data):
    """Trading date of the snapshot, from its ROC-calendar Date field (e.g. 1151201)."""
    try:
        roc = str(data[0]["Date"])
        return f"{int(roc[:-4]) + 1911}-{roc[-4:-2]}-{roc[-2:]}"
    except Exception:
        return None


def main():
    today = (datetime.now(timezone.utc) + timedelta(hours=8)).date().isoformat()  # Taipei date
    ok = 0
    for name, path in ENDPOINTS.items():
        try:
            data = get(path)
        except Exception as exc:
            print(f"failed {name}: {exc}", file=sys.stderr)
            continue
        folder = OUT / name
        folder.mkdir(parents=True, exist_ok=True)
        stamp = data_date(data) or today
        (folder / f"{stamp}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"ok {name}: {len(data) if isinstance(data, list) else 1} records")
        ok += 1
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
