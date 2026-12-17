# -*- coding: utf-8 -*-
import sys
import html
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

BASE = Path(__file__).parent
sys.path.append(str(BASE))
import analytics as A

DATA_DIR = BASE / "data"
ACC_COLORS = {"A": "#1F4E78", "B": "#E67E22", "C": "#8E44AD", "D": "#27AE60"}
ACC_LIGHT = {"A": "#EAF2FB", "B": "#FDF0E1", "C": "#F3E8F7", "D": "#E8F7EE"}

PERSONA = {
    "A": {"emoji": "🎯", "name": "白马锚定派", "tag": "熟悉大白马 · 亏了会慌 · 想摊低成本", "color": "#1F4E78", "bg": "#EAF2FB"},
    "B": {"emoji": "🧱", "name": "重仓死扛派", "tag": "重仓套牢 · 处置效应 · 等回本", "color": "#E67E22", "bg": "#FDF0E1"},
    "C": {"emoji": "🚀", "name": "高频追风派", "tag": "107 笔 · 追涨 · 熟悉偏差拉满", "color": "#8E44AD", "bg": "#F3E8F7"},
    "D": {"emoji": "🛡️", "name": "低换手稳健派", "tag": "7 笔 · 0.23x 换手 · 唯一正收益", "color": "#27AE60", "bg": "#E8F7EE"},
}

SHORT = {
    "锚定/补仓摊薄": "锚定/补仓",
    "损失厌恶/亏损卖出": "损失厌恶",
    "追涨/FOMO": "追涨/FOMO",
    "过度自信/换手": "过度自信",
    "处置效应/卖盈家": "处置效应",
    "行动偏见/首月交易": "行动偏见",
    "心理账户/稳健偏好": "心理账户",
    "熟悉偏差/重复交易": "熟悉偏差",
}

st.set_page_config(page_title="四账户行为显微镜 🧪", page_icon="🧪", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
[data-testid="stToolbar"] {visibility: hidden;}
.block-container {padding-top: 3.4rem; padding-bottom: 2rem; max-width: 1400px;}
.stApp {background: linear-gradient(180deg, #F5F9FF 0%, #FFFFFF 32%);}
.big-title {font-size: 2.3rem; font-weight: 900; color: #163A5F; letter-spacing: -0.03em;}
.subtitle {color: #5B6B7C; font-size: 1.02rem; margin-top: -0.2rem; margin-bottom: 0.6rem;}
.section-title {font-size: 1.25rem; font-weight: 800; color: #163A5F; margin: 0.9rem 0 0.4rem 0;}
.group-card {background: linear-gradient(135deg, #163A5F 0%, #2E86C1 100%); color: #fff; border-radius: 22px; padding: 22px 26px; box-shadow: 0 10px 26px rgba(22,58,95,0.18);}
.group-label {font-size: 0.80rem; opacity: 0.82;}
.group-value {font-size: 2.0rem; font-weight: 900; line-height: 1.15;}
.group-sub {font-size: 0.86rem; opacity: 0.9;}
.account-card {border-radius: 18px; padding: 15px 16px; border: 2px solid #E5E7EB; box-shadow: 0 6px 18px rgba(15,23,42,0.06); min-height: 232px;}
.account-name {font-size: 0.94rem; font-weight: 800; color: #0F172A; white-space: nowrap;}
.account-tag {display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.60rem; font-weight: 700; color: #fff; white-space: nowrap;}
.account-value {font-size: 1.52rem; font-weight: 900; line-height: 1.15; margin-top: 8px; color: #0F172A; white-space: nowrap; letter-spacing: -0.02em;}
.account-return {font-size: 0.92rem; font-weight: 800;}
.account-meta {font-size: 0.72rem; color: #64748B; margin-top: 5px;}
.chip {display: inline-block; padding: 3px 8px; border-radius: 999px; background: #FFFFFFCC; border: 1px solid #E2E8F0; font-size: 0.68rem; color: #334155; margin: 2px 3px 2px 0;}
.verdict-card {background: #fff; border-radius: 16px; padding: 14px 16px; border: 1px solid #E5E7EB; box-shadow: 0 4px 14px rgba(15,23,42,0.05); min-height: 142px;}
.verdict-emoji {font-size: 1.7rem;}
.mini-card {background: #fff; border-radius: 14px; padding: 12px 14px; border: 1px solid #E5E7EB; box-shadow: 0 3px 10px rgba(15,23,42,0.04); min-height: 88px;}
.medal-card {background: #fff; border-radius: 18px; padding: 16px 18px; border: 1px solid #E5E7EB; box-shadow: 0 6px 18px rgba(15,23,42,0.06); min-height: 190px;}
.medal {font-size: 2.0rem;}
.receipt {background: #FFFDF5; border: 2px dashed #94A3B8; border-radius: 16px; padding: 18px 20px; box-shadow: 0 6px 18px rgba(15,23,42,0.05); font-family: Consolas, "Microsoft YaHei", monospace;}
.receipt-title {font-size: 1.25rem; font-weight: 900; color: #163A5F; text-align: center; letter-spacing: 0.08em;}
.receipt-sub {text-align: center; color: #64748B; font-size: 0.78rem; margin-bottom: 10px;}
.receipt-row {display: flex; justify-content: space-between; padding: 7px 0; border-bottom: 1px dashed #CBD5E1; font-size: 0.92rem;}
.receipt-total {display: flex; justify-content: space-between; padding-top: 10px; font-size: 1.10rem; font-weight: 900; color: #B91C1C;}
.receipt-foot {margin-top: 8px; color: #475569; font-size: 0.80rem; text-align: center;}
.legend-chip {display: inline-block; padding: 5px 10px; border-radius: 999px; margin: 0 6px 6px 0; font-size: 0.80rem; background: #fff; border: 1px solid #E2E8F0;}
</style>
""", unsafe_allow_html=True)


@st.cache_data
def get_data():
    return A.load_data(DATA_DIR)


trades, positions, compare, group, prices = get_data()
scores = A.compute_behavior_scores(trades, compare, prices)
turnover = A.compute_turnover(trades)
bench = A.benchmark_returns(prices)
group_row = group[group["账户"] == "小组合计"].iloc[0]
compare_total = compare[compare["账户"] == "小组合计"].iloc[0]
compare_accts = compare[compare["账户"].isin(A.ACCOUNTS)].copy().set_index("账户")
scores_idx = scores.set_index("账户")


def top_biases(acc, n=2):
    s = scores_idx.loc[acc, A.BIAS_COLS].astype(float).sort_values(ascending=False)
    return [(SHORT[k], float(s[k])) for k in s.index[:n]]


def account_card(acc, selected="全部"):
    row = compare_accts.loc[acc]
    p = PERSONA[acc]
    dim = selected != "全部" and selected != acc
    border = p["color"] if selected == acc else ("#E5E7EB" if not dim else "#F1F5F9")
    opacity = "1" if not dim else "0.42"
    chips = "".join(f'<span class="chip">{html.escape(name)} {val:.0f}</span>' for name, val in top_biases(acc))
    ret = float(row["总收益率"])
    ret_color = "#C0392B" if ret >= 0 else "#16A34A"
    return f"""
    <div class="account-card" style="background:{p['bg']}; border-color:{border}; opacity:{opacity};">
      <div style="display:flex; justify-content:space-between; align-items:center; gap:6px;">
        <div class="account-name">{p['emoji']} 账户 {acc}</div>
        <span class="account-tag" style="background:{p['color']};">{html.escape(p['name'])}</span>
      </div>
      <div class="account-value">{float(row['期末资产(元)'])/10000:,.2f} 万</div>
      <div class="account-return" style="color:{ret_color};">{ret:+.2%}</div>
      <div class="account-meta">交易 {int(row['交易笔数'])} 笔 ｜ 换手 {turnover[acc]:.2f}x</div>
      <div style="margin-top:8px;">{chips}</div>
      <div class="account-meta" style="margin-top:7px;">{html.escape(p['tag'])}</div>
    </div>
    """


def verdict_card(emoji, title, text, color):
    return f"""
    <div class="verdict-card" style="border-top:4px solid {color};">
      <div class="verdict-emoji">{emoji}</div>
      <div style="font-weight:800; color:#0F172A; margin:2px 0 4px 0;">{html.escape(title)}</div>
      <div style="font-size:0.84rem; color:#475569; line-height:1.55;">{html.escape(text)}</div>
    </div>
    """


# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("## 🧪 四账户行为显微镜")
    st.caption("行为金融学 · 炒股大赛小组项目")
    st.markdown("---")
    st.markdown("### 🎮 怎么玩")
    st.markdown("- 顶部胶囊选 **全部 / A / B / C / D**，下面卡片和图表会跟着高亮或过滤\n- 5 个 tab 随便点：总览、行为指纹、情绪 K 线、行为税单、四账户对比\n- 行为税单可以勾选/取消场景，看“如果重来”")
    st.markdown("---")
    st.markdown("### 📦 数据")
    st.markdown("- **168** 笔交易 · **36** 个持仓 · **4** 个账户\n- 各 100 万，合计 400 万\n- 行情：腾讯证券前复权日线 2026-07-01 至 12-04\n- 基准：沪深300 / 上证指数")
    st.markdown("---")
    st.caption("N=4，行为分数为自建探索性指标；反事实为事后视角；仅用于课程展示，不构成投资建议。")
    st.caption("注：C 账户为可见流水补录，部分数据为推算（见工作簿「C合并核对」）；C/D 的情绪字段部分为未记录。")


# ---------------- Header ----------------
st.markdown('<div class="big-title">四账户行为显微镜 🧪</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">4 个人 · 4 个账户 · 各 100 万 · 同一段行情：谁被偏差带走了？</div>', unsafe_allow_html=True)

selected = st.pills(
    "🎯 选一个账户（或看全部）",
    ["全部", "A", "B", "C", "D"],
    default="全部",
    selection_mode="single",
    key="global_acc",
)
if selected is None:
    selected = "全部"
st.caption("点上面的胶囊，下面的账户卡片、柱状图和对比表会跟着高亮/过滤。")
st.caption("人格标签是组内玩笑式总结，不是诊断；分数只用于组内对比。")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["🏠 总览", "🧬 行为指纹", "📈 情绪 K 线", "🧾 行为税单", "🏆 四账户对比"])

# =========================================================
# Tab 1 总览
# =========================================================
with tab1:
    group_ret = float(group_row["账户收益率"])
    group_final = float(group_row["期末资产(元)"])
    group_trades = int(compare_total["交易笔数"])
    hs300 = bench.get("沪深300", float("nan"))
    excess = group_ret - hs300
    st.markdown(f"""
    <div class="group-card">
      <div class="group-label">小组总览 · 4 个账户 · 各 100 万</div>
      <div style="display:flex; gap:34px; flex-wrap:wrap; margin-top:10px; align-items:flex-end;">
        <div><div class="group-label">期末资产</div><div class="group-value">{group_final/10000:,.2f} 万</div></div>
        <div><div class="group-label">小组收益率</div><div class="group-value">{group_ret:+.2%}</div></div>
        <div><div class="group-label">总交易</div><div class="group-value">{group_trades} 笔</div></div>
        <div><div class="group-label">相对沪深300</div><div class="group-value">{excess:+.2%}</div><div class="group-sub">沪深300 {hs300:+.2%} · 上证 {bench.get('上证指数', float('nan')):+.2%}</div></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-title">四个账户，四种人格</div>', unsafe_allow_html=True)
    cols = st.columns(4)
    for col, acc in zip(cols, A.ACCOUNTS):
        with col:
            st.markdown(account_card(acc, selected), unsafe_allow_html=True)

    st.markdown('<div class="section-title">谁跑赢了基准？</div>', unsafe_allow_html=True)
    bar = []
    for acc in A.ACCOUNTS:
        bar.append({"名称": f"账户 {acc}", "收益率": float(compare_accts.loc[acc, "总收益率"]), "kind": "账户"})
    for name, v in bench.items():
        bar.append({"名称": name, "收益率": v, "kind": "基准"})
    bar_df = pd.DataFrame(bar)
    colors = []
    for _, r in bar_df.iterrows():
        v = r["收益率"]
        if r["kind"] == "基准":
            colors.append("#94A3B8")
        elif selected != "全部" and r["名称"] != f"账户 {selected}":
            colors.append("#E2E8F0")
        else:
            colors.append("#EF4444" if v >= 0 else "#22C55E")
    fig = go.Figure(go.Bar(
        x=bar_df["名称"], y=bar_df["收益率"], marker_color=colors,
        text=[f"{v:+.2%}" for v in bar_df["收益率"]], textposition="outside", cliponaxis=False,
    ))
    fig.update_layout(height=360, yaxis_tickformat=".0%", yaxis_title="区间收益率",
                      margin=dict(l=10, r=10, t=20, b=10), showlegend=False,
                      font=dict(family="Microsoft YaHei, SimHei, sans-serif"))
    fig.update_yaxes(range=[min(bar_df["收益率"]) - 0.05, max(bar_df["收益率"]) + 0.05])
    st.plotly_chart(fig, width="stretch")
    st.caption("账户收益为汇总表/App 口径；基准为 2026-09-11 至 12-04 收盘。")

    st.markdown('<div class="section-title">吃瓜结论</div>', unsafe_allow_html=True)
    v1, v2, v3, v4 = st.columns(4)
    with v1:
        st.markdown(verdict_card("🛡️", "D · 低换手稳赢家", "+1.84%，只做 7 笔，换手 0.23x；稳健偏好 93.5。少动 + 拿住中国银行。", "#27AE60"), unsafe_allow_html=True)
    with v2:
        st.markdown(verdict_card("🚀", "C · 高频追风选手", "-9.72%，107 笔，换手 13.76x；追涨/FOMO 56.1，熟悉偏差 100。", "#8E44AD"), unsafe_allow_html=True)
    with v3:
        st.markdown(verdict_card("🎯", "A · 白马锚定选手", "-0.90%，亏损卖出 83.2、锚定/补仓 40.8；雪人是最贵的一次 FOMO。", "#1F4E78"), unsafe_allow_html=True)
    with v4:
        st.markdown(verdict_card("🧱", "B · 重仓死扛选手", "-3.63%，锚定/补仓 52.0、亏损卖出 80.1；重仓套牢 + 处置效应。", "#E67E22"), unsafe_allow_html=True)

# =========================================================
# Tab 2 行为指纹
# =========================================================
with tab2:
    st.markdown('<div class="section-title">四账户行为指纹（0—100）</div>', unsafe_allow_html=True)
    st.caption("分数越高，越偏向该行为。自建探索性指标，仅用于组内对比，不是学术量表。")
    sel_accs = st.pills("显示哪些账户", A.ACCOUNTS, default=A.ACCOUNTS, selection_mode="multi", key="radar_accs")
    if not sel_accs:
        sel_accs = A.ACCOUNTS

    heat = scores_idx[A.BIAS_COLS].rename(columns=SHORT)
    fig_h = px.imshow(
        heat, text_auto=".0f", aspect="auto", zmin=0, zmax=100,
        color_continuous_scale=["#F8FAFC", "#FDE68A", "#FB923C", "#EF4444"],
        labels=dict(x="偏差", y="账户", color="分数"),
    )
    fig_h.update_layout(height=340, coloraxis_showscale=False, margin=dict(l=10, r=10, t=20, b=10),
                        font=dict(family="Microsoft YaHei, SimHei, sans-serif"))
    fig_h.update_xaxes(side="top", tickangle=0, tickfont=dict(size=11))
    st.plotly_chart(fig_h, width="stretch")
    st.caption("热力图：一眼看谁在哪一格最“红”。")

    fig = go.Figure()
    theta = [SHORT[c] for c in A.BIAS_COLS] + [SHORT[A.BIAS_COLS[0]]]
    for acc in sel_accs:
        row = scores_idx.loc[acc]
        r = [float(row[c]) for c in A.BIAS_COLS] + [float(row[A.BIAS_COLS[0]])]
        fig.add_trace(go.Scatterpolar(
            r=r, theta=theta, fill="toself", name=f"{PERSONA[acc]['emoji']} 账户 {acc}",
            line=dict(color=ACC_COLORS[acc], width=2.5),
            fillcolor=ACC_LIGHT[acc], opacity=0.55,
            hovertemplate="%{theta}<br>账户 " + acc + "：%{r:.0f}<extra></extra>",
        ))
    fig.update_layout(
        height=560,
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100], tickvals=[20, 40, 60, 80, 100], tickfont=dict(size=10)),
            angularaxis=dict(tickfont=dict(size=12)),
        ),
        legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center"),
        margin=dict(l=80, r=80, t=60, b=30),
        font=dict(family="Microsoft YaHei, SimHei, sans-serif"),
    )
    st.plotly_chart(fig, width="stretch")

    st.markdown('<div class="section-title">人格小卡：TOP 2 偏差</div>', unsafe_allow_html=True)
    bc = st.columns(4)
    for col, acc in zip(bc, A.ACCOUNTS):
        tb = top_biases(acc, 2)
        chips = "".join(f'<span class="chip">{html.escape(k)} {v:.0f}</span>' for k, v in tb)
        col.markdown(f"""
        <div class="mini-card" style="border-top:4px solid {ACC_COLORS[acc]};">
          <div style="font-weight:800; color:#0F172A;">{PERSONA[acc]['emoji']} 账户 {acc} · {PERSONA[acc]['name']}</div>
          <div style="margin-top:8px;">{chips}</div>
        </div>
        """, unsafe_allow_html=True)

    with st.expander("分数怎么算？（点击展开）"):
        st.markdown("""
- **锚定/补仓**：同一持仓中，低于首次买入价的加仓金额 ÷ 总买入金额 × 2（上限 100）。  
- **损失厌恶/亏损卖出**：亏损卖出金额 ÷ 卖出总金额。越高越容易在亏损时卖出（可能是止损，也可能是恐慌）。  
- **追涨/FOMO**：买入前一交易日 5 日涨幅 > 5% 的买入金额 ÷ 总买入金额。夜单/盘前单按实际执行日的前一交易日取行情。  
- **过度自信/换手**：换手率 × 50（上限 100）；换手率 =（买入金额 + 卖出金额）/ 100 万。  
- **处置效应/卖盈家**：盈利卖出金额 ÷ 卖出总金额。简单代理，不等同于严格的“持有天数”检验。  
- **行动偏见/首月交易**：9 月交易笔数 ÷ 全期交易笔数。  
- **心理账户/稳健偏好**：银行、中国建筑、中国海油、长江电力、中煤能源、云南白药、美的集团、格力电器等防御标的买入金额 ÷ 总买入金额。  
- **熟悉偏差/重复交易**：同一标的交易 ≥ 2 次的买入金额 ÷ 总买入金额。  
- 样本只有 4 个账户，分数用于展示差异，不做统计推断。
        """)


# =========================================================
# Tab 3 情绪 K 线
# =========================================================
def emotion_group(e):
    e = str(e)
    if any(k in e for k in ["恐慌", "焦虑", "紧张", "失望", "后悔", "痛", "难受", "害怕", "不甘心"]):
        return "负面/焦虑"
    if any(k in e for k in ["上头", "怕错过", "兴奋"]):
        return "冲动/FOMO"
    if any(k in e for k in ["看好", "期待", "安心", "轻松", "满意", "庆幸", "平静"]):
        return "正面/安心"
    return "未记录"


EMO_COLOR = {"负面/焦虑": "#8E44AD", "冲动/FOMO": "#E67E22", "正面/安心": "#27AE60", "未记录": "#9CA3AF"}

with tab3:
    st.markdown('<div class="section-title">把“当时怎么想”叠在 K 线上</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="margin-bottom:8px;">
      <span class="legend-chip">😱 紫 · 负面/焦虑</span>
      <span class="legend-chip">🔥 橙 · 冲动/FOMO</span>
      <span class="legend-chip">😌 绿 · 正面/安心</span>
      <span class="legend-chip">⚪ 灰 · 未记录</span>
    </div>
    """, unsafe_allow_html=True)
    c1, c2 = st.columns([1, 3])
    default_acc = selected if selected in A.ACCOUNTS else "A"
    with c1:
        acc = st.pills("账户", A.ACCOUNTS, default=default_acc, selection_mode="single", key="kline_acc")
        if acc is None:
            acc = default_acc
    sub_all = trades[trades["账户"] == acc]
    stock_list = (sub_all.groupby(["代码", "标的"]).size().reset_index(name="n")
                  .sort_values(["n", "代码"], ascending=[False, True]))
    options = [f"{r['代码']} {r['标的']}（{int(r['n'])} 笔）" for _, r in stock_list.iterrows()]
    default_idx = 0
    if acc == "A":
        for i, opt in enumerate(options):
            if opt.startswith("002639"):
                default_idx = i
                break
    with c2:
        sel = st.selectbox("选一只股票", options, index=default_idx, key="kline_stock")
    code = sel.split()[0]
    name = stock_list[stock_list["代码"] == code].iloc[0]["标的"]

    p = prices[prices["code"] == code].sort_values("date")
    d = sub_all[sub_all["代码"] == code].sort_values("日期")
    if p.empty:
        st.warning("这只股票没有行情数据（可能代码缺失/停牌）。")
    else:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=p["date"], y=p["close"], mode="lines", name="收盘价",
                                 line=dict(color="#0F172A", width=2.2)))
        fig.add_trace(go.Scatter(x=p["date"], y=p["ma20"], mode="lines", name="MA20",
                                 line=dict(color="#F59E0B", width=1.2, dash="dot")))
        fig.add_trace(go.Scatter(x=p["date"], y=p["ma60"], mode="lines", name="MA60",
                                 line=dict(color="#8E44AD", width=1.2, dash="dot")))
        for side, symbol, label in [("买入", "triangle-up", "买入"), ("卖出", "triangle-down", "卖出")]:
            dd = d[d["方向"] == side]
            if len(dd) == 0:
                continue
            groups = dd["当时情绪"].map(emotion_group)
            colors = [EMO_COLOR.get(g, "#9CA3AF") for g in groups]
            custom = dd[["方向", "数量(股)", "价格(元)", "金额(元)", "当时情绪", "当时理由", "现在回看"]].values
            fig.add_trace(go.Scatter(
                x=dd["日期"], y=dd["价格(元)"], mode="markers", name=label,
                marker=dict(symbol=symbol, size=15, color=colors, line=dict(color="white", width=1.5)),
                customdata=custom,
                hovertemplate=(
                    "<b>%{customdata[0]}</b> ｜ %{x|%Y-%m-%d}<br>"
                    "数量：%{customdata[1]:,.0f} 股 ｜ 价格：%{customdata[2]:.2f} 元<br>"
                    "金额：%{customdata[3]:,.0f} 元<br>"
                    "情绪：%{customdata[4]}<br>"
                    "当时理由：%{customdata[5]}<br>"
                    "现在回看：%{customdata[6]}<extra></extra>"
                ),
            ))
        fig.update_layout(
            height=560, hovermode="closest",
            legend=dict(orientation="h", y=1.06, x=0, title=""),
            margin=dict(l=10, r=10, t=40, b=10), yaxis_title="价格（前复权）",
            font=dict(family="Microsoft YaHei, SimHei, sans-serif"),
        )
        st.plotly_chart(fig, width="stretch")
        st.caption(f"账户 {acc} ｜ {code} {name} ｜ 标记颜色：紫=负面/焦虑，橙=冲动/FOMO，绿=正面/安心，灰=未记录。价格为前复权日线；夜单/盘前单按原始委托时间显示。")

        show_cols = ["日期", "委托时间", "方向", "数量(股)", "价格(元)", "金额(元)", "当时情绪", "当时理由", "现在回看"]
        st.dataframe(d[show_cols].assign(日期=d["日期"].dt.strftime("%Y-%m-%d")), hide_index=True, width="stretch")

# =========================================================
# Tab 4 行为税单
# =========================================================
with tab4:
    st.markdown('<div class="section-title">🧾 行为税单：给偏差标个价</div>', unsafe_allow_html=True)
    st.caption("以账户 A 为例。事后视角，不是当时可预见；未扣费；仅用于行为讨论。")
    actual_final = float(compare_accts.loc["A", "期末资产(元)"])
    scenarios = A.counterfactual_scenarios(prices)

    cols = st.columns(4)
    selected_cf = []
    for i, (col, s) in enumerate(zip(cols, scenarios)):
        with col:
            on = st.checkbox(f"{s['name']}", value=True, key=f"cf_{i}")
            st.caption(f"{s['delta']:+,.0f} 元")
            if on:
                selected_cf.append(s)

    total_delta = sum(s["delta"] for s in selected_cf)
    m1, m2, m3 = st.columns(3)
    m1.metric("实际期末资产（元）", f"{actual_final:,.0f}")
    m2.metric("如果重来（元）", f"{actual_final + total_delta:,.0f}")
    m3.metric("行为税合计（元）", f"{total_delta:+,.0f}", delta_color="inverse")

    left, right = st.columns([0.95, 1.35])
    with left:
        if selected_cf:
            rows_html = "".join(
                f'<div class="receipt-row"><span>{html.escape(s["name"])}</span><span>+{s["delta"]:,.0f}</span></div>'
                for s in selected_cf
            )
            st.markdown(f"""
            <div class="receipt">
              <div class="receipt-title">🧾 行为税单</div>
              <div class="receipt-sub">账户 A · 事后反事实 · 未扣费</div>
              {rows_html}
              <div class="receipt-total"><span>合计行为税</span><span>+{total_delta:,.0f}</span></div>
              <div class="receipt-foot">实际 {actual_final:,.0f} → 如果重来 {actual_final + total_delta:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("至少勾选一个场景，生成你的行为税单。")
    with right:
        if selected_cf:
            names = [s["name"] for s in selected_cf][::-1]
            vals = [s["delta"] for s in selected_cf][::-1]
            fig = go.Figure(go.Bar(
                x=vals, y=names, orientation="h", marker_color="#EF4444",
                text=[f"+{v:,.0f}" for v in vals], textposition="outside", cliponaxis=False,
            ))
            fig.update_layout(
                height=max(260, 56 * len(selected_cf) + 80),
                xaxis_title="少亏 / 多赚（元）", xaxis_tickformat=",.0f",
                margin=dict(l=10, r=60, t=20, b=10), showlegend=False,
                font=dict(family="Microsoft YaHei, SimHei, sans-serif"),
            )
            st.plotly_chart(fig, width="stretch")
        else:
            st.caption("勾选左侧场景后，这里会出现“哪笔税最贵”的条形图。")

    df_cf = pd.DataFrame([{"反事实场景": s["name"], "差额(元)": s["delta"], "说明": s["desc"]} for s in scenarios])
    st.dataframe(df_cf.style.format({"差额(元)": "{:+,.0f}"}), hide_index=True, width="stretch")
    st.warning("注意：茅台“持有到 10/16 收盘 1329”是事后选择，不是当时能预见的；它的机会成本最大（约 +2.8 万），但雪人/比亚迪补仓才是当时更典型的可避免偏差。")

# =========================================================
# Tab 5 四账户对比
# =========================================================
with tab5:
    st.markdown('<div class="section-title">🏆 四账户对照：同一段行情，四种做法</div>', unsafe_allow_html=True)
    st.caption("N=4 的探索性对照，不做统计显著性检验；看差异，不看因果。C 为可见流水估算（见工作簿「C合并核对」）。")

    order = compare_accts["总收益率"].sort_values(ascending=False).index.tolist()
    medals = ["🥇", "🥈", "🥉", "🎖️"]
    mc = st.columns(4)
    for col, acc, medal in zip(mc, order, medals):
        row = compare_accts.loc[acc]
        p = PERSONA[acc]
        ret = float(row["总收益率"])
        ret_color = "#C0392B" if ret >= 0 else "#16A34A"
        col.markdown(f"""
        <div class="medal-card" style="border-top:5px solid {p['color']};">
          <div class="medal">{medal}</div>
          <div style="font-weight:800; color:#0F172A;">{p['emoji']} 账户 {acc} · {p['name']}</div>
          <div style="font-size:1.7rem; font-weight:900; color:{ret_color}; margin-top:6px;">{ret:+.2%}</div>
          <div class="account-meta">交易 {int(row['交易笔数'])} 笔 ｜ 换手 {turnover[acc]:.2f}x</div>
          <div class="account-meta" style="margin-top:6px;">{html.escape(p['tag'])}</div>
        </div>
        """, unsafe_allow_html=True)

    comp = compare.reset_index()
    show = comp[comp["账户"].isin(A.ACCOUNTS)].copy()
    show["换手率(倍)"] = show["账户"].map(turnover)
    show["人格"] = show["账户"].map(lambda x: f"{PERSONA[x]['emoji']} {PERSONA[x]['name']}")

    fig = px.scatter(
        show, x="换手率(倍)", y="总收益率", size="交易笔数", color="账户",
        color_discrete_map=ACC_COLORS, text="账户", hover_name="人格",
        hover_data={"交易笔数": True, "换手率(倍)": ":.2f", "总收益率": ":.2%"},
        size_max=70,
    )
    fig.update_traces(textposition="top center", textfont=dict(size=16, color="#0F172A"))
    fig.add_hline(y=bench.get("沪深300", -0.1118), line_dash="dash", line_color="#94A3B8",
                  annotation_text=f"沪深300 {bench.get('沪深300', -0.1118):+.2%}", annotation_position="bottom right")
    fig.update_layout(height=470, xaxis_title="换手率（倍）", yaxis_title="总收益率",
                      yaxis_tickformat=".0%", legend=dict(orientation="h", y=1.08, x=0.5, xanchor="center"),
                      margin=dict(l=10, r=10, t=40, b=10),
                      font=dict(family="Microsoft YaHei, SimHei, sans-serif"))
    st.plotly_chart(fig, width="stretch")

    display = show[["账户", "人格", "期末资产(元)", "总收益率", "交易笔数", "换手率(倍)", "胜率(%)", "主要偏差", "最想重来的交易"]].copy()
    st.dataframe(
        display.style.format({"期末资产(元)": "{:,.0f}", "总收益率": "{:+.2%}", "换手率(倍)": "{:.2f}", "胜率(%)": "{:.1f}"}),
        hide_index=True, width="stretch",
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(verdict_card("🛡️", "D 做对了什么", "+1.84%，换手 0.23x，只做 7 笔；稳健偏好 93.5，拿住中国银行。低换手 + 低估值。", "#27AE60"), unsafe_allow_html=True)
    with c2:
        st.markdown(verdict_card("🚀", "C 做错了什么", "-9.72%，107 笔，换手 13.76x；追涨/FOMO 56.1，锚定/补仓 71.2。高频换仓 + 追涨。", "#8E44AD"), unsafe_allow_html=True)
    with c3:
        st.markdown(verdict_card("📊", "小组 vs 基准", "小组 -3.10%，沪深300 -11.18%：跑赢基准 +8.08pct；但四账户内部差异远大于基准差异。", "#1F4E78"), unsafe_allow_html=True)

st.markdown("---")
st.caption("数据来源：四账户持仓生命周期.xlsx ｜ 行情：腾讯证券前复权日线 ｜ 行为分数与反事实为课程展示用的探索性指标。")
