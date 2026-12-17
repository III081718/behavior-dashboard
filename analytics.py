# -*- coding: utf-8 -*-
"""数据加载与行为指标计算（四账户行为显微镜）"""
from pathlib import Path
import datetime as dt
import numpy as np
import pandas as pd

ACCOUNTS = ["A", "B", "C", "D"]

BIAS_COLS = [
    "锚定/补仓摊薄",
    "损失厌恶/亏损卖出",
    "追涨/FOMO",
    "过度自信/换手",
    "处置效应/卖盈家",
    "行动偏见/首月交易",
    "心理账户/稳健偏好",
    "熟悉偏差/重复交易",
]

DEFENSIVE_KEYS = ["银行", "中国建筑", "中国海油", "长江电力", "中煤能源", "云南白药", "美的集团", "格力电器"]


def _code(x):
    s = str(x)
    if s.endswith(".0"):
        s = s[:-2]
    return s.zfill(6)


def _time_obj(s):
    s = str(s)
    for fmt in ("%H:%M:%S", "%H:%M"):
        try:
            return dt.datetime.strptime(s[:8], fmt).time()
        except Exception:
            pass
    return dt.time(10, 0)


def _exec_date(row):
    """把夜单/盘前单映射到实际执行的交易日（用于取前一交易日行情）"""
    d = row["日期"]
    if pd.isna(d):
        return pd.NaT
    t = _time_obj(row.get("委托时间", "10:00:00"))
    if t < dt.time(9, 15) or t >= dt.time(15, 0):
        return pd.Timestamp(d.date()) + pd.Timedelta(days=1)
    return pd.Timestamp(d.date())


def load_data(data_dir):
    data_dir = Path(data_dir)
    xlsx = data_dir / "四账户持仓生命周期.xlsx"

    trades = pd.read_excel(xlsx, sheet_name="交易流水")
    trades = trades.dropna(subset=["序号"]).copy()
    trades["代码"] = trades["代码"].map(_code)
    trades["日期"] = pd.to_datetime(trades["日期"], errors="coerce")
    trades["账户"] = trades["账户"].astype(str).str.strip()
    for c in ["价格(元)", "金额(元)", "数量(股)"]:
        trades[c] = pd.to_numeric(trades[c], errors="coerce")
    for c in ["标的", "方向", "当时理由", "当时情绪", "现在回看", "委托时间", "持仓ID"]:
        trades[c] = trades[c].fillna("未记录").astype(str)

    positions = pd.read_excel(xlsx, sheet_name="持仓生命周期").dropna(subset=["账户"]).copy()
    positions["账户"] = positions["账户"].astype(str).str.strip()
    positions["代码"] = positions["代码"].map(_code)

    compare = pd.read_excel(xlsx, sheet_name="四账户对比").dropna(subset=["账户"]).copy()
    compare["账户"] = compare["账户"].astype(str).str.strip()
    for c in ["初始资金(元)", "期末资产(元)", "总收益率", "最大回撤(%)", "胜率(%)", "换手率(倍)", "交易笔数"]:
        if c in compare.columns:
            compare[c] = pd.to_numeric(compare[c], errors="coerce")

    group = pd.read_excel(xlsx, sheet_name="小组组合").dropna(subset=["账户"]).copy()
    group["账户"] = group["账户"].astype(str).str.strip()
    for c in ["初始资金(元)", "期末资产(元)", "账户收益率"]:
        if c in group.columns:
            group[c] = pd.to_numeric(group[c], errors="coerce")

    prices = pd.read_csv(data_dir / "prices.csv", dtype={"code": str})
    prices["code"] = prices["code"].map(_code)
    prices["date"] = pd.to_datetime(prices["date"])
    prices = prices.sort_values(["code", "date"]).reset_index(drop=True)
    prices["ret5"] = prices.groupby("code")["close"].pct_change(5)
    prices["ma20"] = prices.groupby("code")["close"].transform(lambda s: s.rolling(20).mean())
    prices["ma60"] = prices.groupby("code")["close"].transform(lambda s: s.rolling(60).mean())

    return trades, positions, compare, group, prices


def compute_turnover(trades):
    out = {}
    for acc in ACCOUNTS:
        sub = trades[trades["账户"] == acc]
        buy_amt = sub[sub["方向"] == "买入"]["金额(元)"].sum()
        sell_amt = sub[sub["方向"] == "卖出"]["金额(元)"].sum()
        out[acc] = (buy_amt + sell_amt) / 1_000_000
    return out


def _ref_ret5(prices, code, exec_date):
    pr = prices[(prices["code"] == code) & (prices["date"] < exec_date)]
    if pr.empty:
        return None
    v = pr.iloc[-1]["ret5"]
    return None if pd.isna(v) else float(v)


def compute_behavior_scores(trades, compare, prices):
    rows = []
    for acc in ACCOUNTS:
        sub = trades[trades["账户"] == acc].copy()
        buy = sub[sub["方向"] == "买入"]
        sell = sub[sub["方向"] == "卖出"]
        tb = buy["金额(元)"].sum()
        ts = sell["金额(元)"].sum()

        # 1) 锚定/补仓摊薄：同一持仓中，比首次买入价更低的加仓金额占比
        lower = 0.0
        for _, g in buy.sort_values("日期").groupby("持仓ID"):
            if len(g) > 1:
                first = g.iloc[0]["价格(元)"]
                lower += g.iloc[1:][g.iloc[1:]["价格(元)"] < first]["金额(元)"].sum()
        anchoring = min(100.0, lower / tb * 200) if tb else 0.0

        # 2) 损失厌恶/亏损卖出：亏损卖出金额占比
        avg = buy.groupby("持仓ID").apply(lambda g: g["金额(元)"].sum() / g["数量(股)"].sum()) if len(buy) else pd.Series(dtype=float)
        loss_amt = 0.0
        profit_amt = 0.0
        for _, r in sell.iterrows():
            pid = r["持仓ID"]
            if pid in avg.index:
                if r["价格(元)"] < avg[pid]:
                    loss_amt += r["金额(元)"]
                else:
                    profit_amt += r["金额(元)"]
        loss_sell = loss_amt / ts * 100 if ts else 0.0
        sell_profit = profit_amt / ts * 100 if ts else 0.0

        # 3) 追涨/FOMO：买入前一日 5 日涨幅 > 5% 的买入金额占比
        fomo = 0.0
        for _, r in buy.iterrows():
            ret = _ref_ret5(prices, r["代码"], _exec_date(r))
            if ret is not None and ret > 0.05:
                fomo += r["金额(元)"]
        fomo_score = min(100.0, fomo / tb * 100) if tb else 0.0

        # 4) 过度自信/换手
        turnover = (tb + ts) / 1_000_000
        turnover_score = min(100.0, float(turnover) * 50)

        # 5) 处置效应/卖盈家：盈利卖出金额占比（简单代理）
        disposition = sell_profit

        # 6) 行动偏见/首月交易：9 月交易笔数占比
        action = (sub["日期"] <= pd.Timestamp("2026-09-30")).sum() / len(sub) * 100 if len(sub) else 0.0

        # 7) 心理账户/稳健偏好：稳健防御标的买入金额占比
        defensive = buy[buy["标的"].str.contains("|".join(DEFENSIVE_KEYS))]["金额(元)"].sum() / tb * 100 if tb else 0.0

        # 8) 熟悉偏差/重复交易：同一标的交易≥2 次的买入金额占比
        cnt = sub["标的"].value_counts()
        fam_names = cnt[cnt >= 2].index
        familiar = buy[buy["标的"].isin(fam_names)]["金额(元)"].sum() / tb * 100 if tb else 0.0

        rows.append({
            "账户": acc,
            "锚定/补仓摊薄": round(float(anchoring), 1),
            "损失厌恶/亏损卖出": round(float(loss_sell), 1),
            "追涨/FOMO": round(float(fomo_score), 1),
            "过度自信/换手": round(float(turnover_score), 1),
            "处置效应/卖盈家": round(float(disposition), 1),
            "行动偏见/首月交易": round(float(action), 1),
            "心理账户/稳健偏好": round(float(defensive), 1),
            "熟悉偏差/重复交易": round(float(familiar), 1),
        })
    return pd.DataFrame(rows)


def benchmark_returns(prices):
    out = {}
    for code, name in [("000300", "沪深300"), ("000001", "上证指数")]:
        p = prices[prices["code"] == code].sort_values("date")
        if p.empty:
            continue
        start = p[p["date"] <= pd.Timestamp("2026-09-11")].iloc[-1]["close"]
        end = p[p["date"] <= pd.Timestamp("2026-12-04")].iloc[-1]["close"]
        out[name] = float(end / start - 1)
    return out


def counterfactual_scenarios(prices):
    """账户 A 的四个事后反事实场景（未扣费，仅用于行为讨论）"""
    def close_on(code, date):
        p = prices[(prices["code"] == code) & (prices["date"] <= pd.Timestamp(date))].sort_values("date")
        return float(p.iloc[-1]["close"]) if len(p) else None

    moutai_close = close_on("600519", "2026-10-16")
    gree_close = close_on("000651", "2026-12-04")
    moutai_txt = f"{moutai_close:.2f}" if moutai_close else "N/A"
    gree_txt = f"{gree_close:.2f}" if gree_close else "N/A"

    moutai_actual = 100 * 1233.42 + 200 * 1236.46
    moutai_hold = 300 * moutai_close if moutai_close else None
    moutai_delta = (moutai_hold - moutai_actual) if moutai_hold else 0.0

    gree_actual = 2000 * 40.47
    gree_hold = 2000 * gree_close if gree_close else None
    gree_delta = (gree_hold - gree_actual) if gree_hold else 0.0

    return [
        {
            "name": "不买雪人集团",
            "delta": 3940.0,
            "desc": "11/11 买 7,000 股、11/13 清仓，实际亏约 3,940；不买则少亏 3,940。",
        },
        {
            "name": "不补比亚迪",
            "delta": 3081.0,
            "desc": "11/11 补 1,700 股、11/16 清 2,000 股；不补、11/16 只卖剩余 300 股，少亏约 3,081。",
        },
        {
            "name": "不恐慌卖茅台",
            "delta": round(float(moutai_delta), 0),
            "desc": f"9/29 以 1233/1236 卖出 300 股；若持有到 10/16 收盘 {moutai_txt}，差额约 +{moutai_delta:,.0f}（事后反事实）。",
        },
        {
            "name": "不提前卖格力",
            "delta": round(float(gree_delta), 0),
            "desc": f"11/18 以 40.47 卖 2,000 股；若持有到 12/4 收盘 {gree_txt}，差额约 +{gree_delta:,.0f}。",
        },
    ]
