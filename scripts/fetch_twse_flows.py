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
        first = date.fromisoformat(data["dates"][0])
        # extend the history backwards a little on every run, up to KEEP_DAYS
        start = max(first - timedelta(days=BACKFILL_DAYS), today - timedelta(days=KEEP_DAYS * 7 // 5))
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
    turnover()
    return 0


TURN_URL = "https://www.twse.com.tw/rwd/zh/afterTrading/FMTQIK?date={d}&response=json"
TURN_OUT = ROOT / "data" / "flows" / "twse_turnover.json"


def turnover(months=38):
    """Daily market turnover (成交金額) from TWSE FMTQIK, one request per month."""
    out = {"source": "Taiwan Stock Exchange open data (FMTQIK), Open Government Data License", "unit": "100 million TWD", "dates": [], "value": []}
    if TURN_OUT.exists():
        out = json.loads(TURN_OUT.read_text(encoding="utf-8"))
    have = dict(zip(out["dates"], out["value"]))
    today = date.today()
    y, m = today.year, today.month
    for k in range(months):
        ym = f"{y}{m:02d}"
        recent = k < 2
        if recent or not any(d.startswith(f"{y}-{m:02d}") for d in have):
            try:
                req = Request(TURN_URL.format(d=ym + "01"), headers={"User-Agent": "Mozilla/5.0 tw-strategy-lab"})
                with urlopen(req, timeout=20) as r:
                    js = json.loads(r.read().decode("utf-8"))
                for row in js.get("data") or []:
                    roc = row[0].split("/")
                    iso = f"{int(roc[0]) + 1911}-{int(roc[1]):02d}-{int(roc[2]):02d}"
                    have[iso] = round(num(row[2]) / YI, 1)
            except Exception as exc:
                print(f"turnover {ym} failed: {exc}", file=sys.stderr)
            time.sleep(1.2)
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    ds = sorted(have)
    out["dates"], out["value"] = ds, [have[d] for d in ds]
    if ds:
        TURN_OUT.parent.mkdir(parents=True, exist_ok=True)
        TURN_OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"turnover: {len(ds)} days")


if __name__ == "__main__":
    sys.exit(main())
