"""
A股双模式监控台 · 自动数据抓取脚本（GitHub Actions 每日定时运行）
输出：docs/data.json
数据源：东方财富公开接口 / akshare（自带异常兜底，单个接口波动不破坏历史基准）
"""
from __future__ import annotations

import datetime as dt
import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "docs" / "data.json"

INDEX_CONFIG = [
    {"id": "sh000001", "name": "上证指数", "code": "000001", "secid": "1.000001"},
    {"id": "sh000300", "name": "沪深300", "code": "000300", "secid": "1.000300"},
    {"id": "sh000510", "name": "中证A500", "code": "000510", "secid": "1.000510"},
    {"id": "sh000905", "name": "中证500", "code": "000905", "secid": "1.000905"},
    {"id": "sh000852", "name": "中证1000", "code": "000852", "secid": "1.000852"},
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://quote.eastmoney.com/",
}


def load_existing() -> Dict[str, Any]:
    if DATA_PATH.exists():
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"indices": {}}


def fetch_em_quote(secid: str) -> Optional[Dict[str, Any]]:
    url = "https://push2.eastmoney.com/api/qt/stock/get"
    params = {
        "secid": secid,
        "fields": "f43,f44,f45,f46,f48,f57,f58,f60,f162,f167,f170",
        "fltt": 2,
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=10)
        r.raise_for_status()
        data = r.json().get("data")
        if data and isinstance(data.get("f43"), (int, float)) and data["f43"] > 0:
            return data
    except Exception as e:
        print(f"[WARN] quote {secid} failed: {e}")
    return None


def fetch_em_kline(secid: str, limit: int = 120) -> List[Dict[str, Any]]:
    url = "https://push2his.eastmoney.com/api/qt/stock/kline/get"
    params = {
        "secid": secid,
        "fields1": "f1,f2,f3",
        "fields2": "f51,f52,f53,f54,f55,f56,f57",
        "klt": 101,
        "fqt": 0,
        "end": "20500101",
        "lmt": limit,
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=12)
        r.raise_for_status()
        klines = (r.json().get("data") or {}).get("klines") or []
        out = []
        for row in klines:
            p = row.split(",")
            if len(p) >= 7:
                out.append(
                    {
                        "date": p[0][5:],  # MM-DD
                        "open": float(p[1]),
                        "close": float(p[2]),
                        "high": float(p[3]),
                        "low": float(p[4]),
                        "amt": round(float(p[6]) / 1e12, 4),  # 万亿
                    }
                )
        return out
    except Exception as e:
        print(f"[WARN] kline {secid} failed: {e}")
    return []


def fetch_market_breadth_akshare() -> Optional[Dict[str, int]]:
    """通过 akshare 获取全市场实时涨跌家数（失败返回 None）"""
    try:
        import akshare as ak  # type: ignore

        df = ak.stock_zh_a_spot_em()
        if df is not None and "涨跌幅" in df.columns:
            chg = df["涨跌幅"].dropna()
            up = int((chg > 0).sum())
            down = int((chg < 0).sum())
            flat = int((chg == 0).sum())
            return {"up": up, "down": down, "flat": flat}
    except Exception as e:
        print(f"[WARN] akshare breadth failed: {e}")
    return None


def fetch_all_a_pe_akshare() -> Optional[float]:
    """尝试通过 akshare 乐咕乐股接口获取全A市盈率"""
    try:
        import akshare as ak  # type: ignore

        df = ak.stock_a_ttm_lyr()
        if df is not None and not df.empty:
            for col in ("middlePETTM", "averagePETTM", "pe"):
                if col in df.columns:
                    val = float(df[col].dropna().iloc[-1])
                    if 5.0 <= val <= 60.0:
                        return round(val, 2)
    except Exception as e:
        print(f"[WARN] akshare all-A PE failed: {e}")
    return None


def main() -> None:
    payload = load_existing()
    bjt = dt.datetime.now(dt.timezone(dt.timedelta(hours=8)))
    payload["updated_bjt"] = bjt.strftime("%Y-%m-%d %H:%M")

    # 1. 沪深两市总成交额（万亿元）
    sh_q = fetch_em_quote("1.000001")
    sz_q = fetch_em_quote("0.399001")
    if sh_q and sz_q and sh_q.get("f48") and sz_q.get("f48"):
        total_trillion = (float(sh_q["f48"]) + float(sz_q["f48"])) / 1e12
        if total_trillion > 0.1:
            payload["turnover"] = round(total_trillion, 2)
            payload["peakTurnover"] = max(float(payload.get("peakTurnover", 3.94)), payload["turnover"])

    # 2. 全市场涨跌家数 & 全A PE
    breadth = fetch_market_breadth_akshare()
    if breadth:
        payload["breadth"] = breadth
    all_a_pe = fetch_all_a_pe_akshare()
    if all_a_pe:
        payload["allAPe"] = all_a_pe

    # 3. 逐个更新 5 大指数
    indices = payload.setdefault("indices", {})
    for cfg in INDEX_CONFIG:
        idx_id = cfg["id"]
        item = indices.get(idx_id, dict(cfg))
        q = fetch_em_quote(cfg["secid"])
        klines = fetch_em_kline(cfg["secid"], limit=120)

        if q:
            item["currentPrice"] = round(float(q["f43"]), 2)
            if isinstance(q.get("f46"), (int, float)) and q["f46"] > 0:
                item["open"] = round(float(q["f46"]), 2)
            if isinstance(q.get("f44"), (int, float)) and q["f44"] > 0:
                item["high"] = round(float(q["f44"]), 2)
            if isinstance(q.get("f45"), (int, float)) and q["f45"] > 0:
                item["low"] = round(float(q["f45"]), 2)
            if isinstance(q.get("f170"), (int, float)):
                item["changePct"] = round(float(q["f170"]), 2)
            if isinstance(q.get("f162"), (int, float)) and q["f162"] > 0:
                item["indexPe"] = round(float(q["f162"]), 2)
            if isinstance(q.get("f167"), (int, float)) and q["f167"] > 0:
                item["pb"] = round(float(q["f167"]), 2)

        if len(klines) >= 20:
            last60 = klines[-60:]
            item["ma60"] = round(sum(k["close"] for k in last60) / len(last60), 2)
            hist_high = max(k["high"] for k in klines)
            item["stageHigh"] = round(max(float(item.get("stageHigh", 0)), hist_high), 2)
            recent30 = klines[-30:]
            item["dates"] = [k["date"] for k in recent30]
            item["closes"] = [k["close"] for k in recent30]
            item["volumes"] = [k["amt"] for k in recent30]
            latest = klines[-1]
            item["open"] = latest["open"]
            item["high"] = latest["high"]
            item["low"] = latest["low"]

        indices[idx_id] = item

    DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"[OK] Updated {DATA_PATH} at {payload['updated_bjt']}")


if __name__ == "__main__":
    main()
