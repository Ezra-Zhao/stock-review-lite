#!/usr/bin/env python3
"""stock-review-lite: generate a factual daily review report for a watchlist.

Reads tickers from watchlist.txt, fetches daily bars from the Yahoo Finance
chart API (free, no API key), computes plain factual metrics, and writes a
Markdown report to reports/YYYY-MM-DD.md, where the date is the latest
trading day present in the data.

Facts only: no ratings, no forecasts, no action suggestions.
Standard library only.
"""

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WATCHLIST = os.path.join(BASE_DIR, "watchlist.txt")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")
NY = ZoneInfo("America/New_York")
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)
HOSTS = ("query1.finance.yahoo.com", "query2.finance.yahoo.com")


def log(msg):
    print(msg, file=sys.stderr)


def read_watchlist(path):
    symbols = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            symbols.append(line.split()[0].upper())
    return symbols


def fetch_daily_bars(symbol):
    """Return a list of dicts: date, open, high, low, close, volume."""
    url_path = "/v8/finance/chart/{}?range=2y&interval=1d".format(
        urllib.parse.quote(symbol, safe="")
    )
    last_err = None
    for host in HOSTS:
        url = "https://" + host + url_path
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            result = payload["chart"]["result"]
            if not result:
                raise ValueError("empty result")
            res = result[0]
            timestamps = res.get("timestamp") or []
            quote = res["indicators"]["quote"][0]
            bars = []
            for i, ts in enumerate(timestamps):
                close = quote["close"][i]
                if close is None:
                    continue
                bars.append(
                    {
                        "date": datetime.fromtimestamp(ts, NY).date(),
                        "open": quote["open"][i],
                        "high": quote["high"][i],
                        "low": quote["low"][i],
                        "close": close,
                        "volume": quote["volume"][i],
                    }
                )
            if not bars:
                raise ValueError("no bars")
            return bars
        except Exception as exc:  # try the mirror host, then give up
            last_err = exc
            log("fetch {} via {} failed: {}".format(symbol, host, exc))
    raise RuntimeError("all hosts failed for {}: {}".format(symbol, last_err))


def mean(values):
    values = [v for v in values if v is not None]
    if not values:
        return None
    return sum(values) / len(values)


def pct(new, old):
    if new is None or old in (None, 0):
        return None
    return (new / old - 1.0) * 100.0


def fmt_pct(value):
    if value is None:
        return "—"
    return "{:+.2f}%".format(value)


def compute_row(symbol, bars):
    latest = bars[-1]
    close = latest["close"]
    prev_close = bars[-2]["close"] if len(bars) >= 2 else None

    prior_volumes = [b["volume"] for b in bars[:-1]][-20:]
    avg_vol = mean(prior_volumes)
    vol_ratio = None
    if latest["volume"] is not None and avg_vol:
        vol_ratio = latest["volume"] / avg_vol

    window = bars[-252:]
    high_52 = max(b["high"] for b in window if b["high"] is not None)
    low_52 = min(b["low"] for b in window if b["low"] is not None)

    ma20 = mean([b["close"] for b in bars[-20:]])
    ma60 = mean([b["close"] for b in bars[-60:]])

    return {
        "symbol": symbol,
        "date": latest["date"],
        "close": close,
        "day_pct": pct(close, prev_close),
        "vol_ratio": vol_ratio,
        "from_high": pct(close, high_52),
        "from_low": pct(close, low_52),
        "vs_ma20": pct(close, ma20),
        "vs_ma60": pct(close, ma60),
    }


def render_report(rows, report_date):
    lines = []
    lines.append("# 自选股复盘日报 · Watchlist Daily Review — {}".format(report_date))
    lines.append("")
    lines.append(
        "Data source: Yahoo Finance end-of-day data (free, no API key). "
        "Volume ratio = latest volume / average of the prior 20 trading days. "
        "52-week range uses the last 252 trading days."
    )
    lines.append("")
    lines.append(
        "| Symbol | Close | Day % | Vol vs 20D Avg | From 52W High | "
        "From 52W Low | vs MA20 | vs MA60 |"
    )
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for row in rows:
        if row.get("unavailable"):
            lines.append(
                "| {} | data unavailable | — | — | — | — | — | — |".format(row["symbol"])
            )
            continue
        vol = "—" if row["vol_ratio"] is None else "{:.2f}×".format(row["vol_ratio"])
        lines.append(
            "| {symbol} | {close:.2f} | {day} | {vol} | {fh} | {fl} | {m20} | {m60} |".format(
                symbol=row["symbol"],
                close=row["close"],
                day=fmt_pct(row["day_pct"]),
                vol=vol,
                fh=fmt_pct(row["from_high"]),
                fl=fmt_pct(row["from_low"]),
                m20=fmt_pct(row["vs_ma20"]),
                m60=fmt_pct(row["vs_ma60"]),
            )
        )
    lines.append("")
    lines.append(
        "Facts only. Not investment advice — no ratings, no forecasts, "
        "no buy/sell suggestions. / 不是投资建议：本报告只整理公开行情事实，"
        "不含评级、预测与买卖建议。"
    )
    lines.append("")
    return "\n".join(lines)


def main():
    symbols = read_watchlist(WATCHLIST)
    if not symbols:
        log("watchlist.txt has no symbols; nothing to do")
        return 1
    rows = []
    report_date = None
    for symbol in symbols:
        try:
            bars = fetch_daily_bars(symbol)
            row = compute_row(symbol, bars)
            rows.append(row)
            if report_date is None or row["date"] > report_date:
                report_date = row["date"]
        except Exception as exc:
            log("marking {} as unavailable: {}".format(symbol, exc))
            rows.append({"symbol": symbol, "unavailable": True})
    if report_date is None:
        log("no data fetched for any symbol; aborting")
        return 1
    os.makedirs(REPORTS_DIR, exist_ok=True)
    out_path = os.path.join(REPORTS_DIR, "{}.md".format(report_date.isoformat()))
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(render_report(rows, report_date))
    log("wrote {}".format(out_path))
    # Final stdout line: the report path relative to the repo root.
    print(os.path.relpath(out_path, BASE_DIR))
    return 0


if __name__ == "__main__":
    sys.exit(main())
