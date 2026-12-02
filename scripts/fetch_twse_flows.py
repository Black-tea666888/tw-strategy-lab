"""Fetch daily net buy/sell of Taiwan's three institutional investor groups.

Source: Taiwan Stock Exchange open data, BFI82U (三大法人買賣金額統計表),
released under the Open Government Data License, Taiwan.
Writes data/flows/twse_institutional.json and appends only missing days.
"""
import json
import pathlib
import sys
import time
from datetime import date, timedelta
from urllib.request import Request, urlopen

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "flows" / "twse_institutional.json"
URL = "https://www.twse.com.tw/rwd/zh/fund/BFI82U?type=day&dayDate={d}&response=json"
BACKFILL_DAYS = 200
KEEP_DAYS = 1100
YI = 1e8  # amounts are stored in 億元 (100 million TWD)


def get(day):
    req = Request(URL.format(d=day.strftime("%Y%m%d")), headers={"User-Agent": "Mozilla/5.0 tw-strategy-lab"})
    with urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode("utf-8"))


def num(s):
    return float(str(s).replace(",", "") or 0)


def parse(js):
    if js.get("stat") != "OK" or not js.get("data"):
        return None
    out = {"foreign": 0.0, "trust": 0.0, "dealer": 0.0, "total": 0.0}
    for row in js["data"]:
        name, diff = row[0], num(row[3]) / YI
        if name.startswith("外資"):
            out["foreign"] += diff
        elif name.startswith("投信"):
            out["trust"] += diff
        elif name.startswith("自營商"):
            out["dealer"] += diff
        elif name.startswith("合計"):
            out["total"] = diff
    return {k: round(v, 2) for k, v in out.items()}


def main():
    data = {"source": "Taiwan Stock Exchange open data (BFI82U), Open Government Data License", "unit": "100 million TWD",
            "dates": [], "foreign": [], "trust": [], "dealer": [], "total": []}
    if OUT.exists():
        data = json.loads(OUT.read_text(encoding="utf-8"))
    have = set(data["dates"])
    today = date.today()
    start = today - timedelta(days=BACKFILL_DAYS)
    if data["dates"]:
        start = max(start, date.fromisoformat(data["dates"][-1]) + timedelta(days=1))
    added, errors, day = 0, 0, start
    while day <= today:
        if day.weekday() < 5 and day.isoformat() not in have:
            try:
                row = parse(get(day))
                if row:
                    data["dates"].append(day.isoformat())
                    for k in ("foreign", "trust", "dealer", "total"):
                        data[k].append(row[k])
                    added += 1
            except Exception as exc:
                errors += 1
                print(f"failed {day}: {exc}", file=sys.stderr)
                if errors >= 8 and added == 0:
                    print("too many failures; stopping", file=sys.stderr)
                    break
            time.sleep(1.2)
        day += timedelta(days=1)
    order = sorted(range(len(data["dates"])), key=lambda i: data["dates"][i])[-KEEP_DAYS:]
    for k in ("dates", "foreign", "trust", "dealer", "total"):
        data[k] = [data[k][i] for i in order]
    if data["dates"]:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"added {added} days, {len(data['dates'])} total, {errors} errors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
