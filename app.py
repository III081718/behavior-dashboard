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

# 投资名人堂：把 4 个账户的行为风格类比成知名投资者/机构
# 仅用于课程展示的趣味类比：比的是“行为模式”，不是收益率或能力。
HALL = {
    "D": {
        "initials": "WB",
        "title": "迷你伯克希尔",
        "mirror": "沃伦·巴菲特 × 查理·芒格",
        "mirror_sub": "伯克希尔搭档 · 低换手 · 能力圈 · 拿得住",
        "tags": ["换手 0.23x", "稳健偏好 93.5", "唯一正收益"],
        "quote": "“别人贪婪时我恐惧，别人恐惧时我贪婪。”——巴菲特",
        "extra": "另一面：芒格式等待——“赚大钱不靠买卖，靠等待。”",
        "like": [
            "换手 0.23x 全组最低，只做 7 笔；拿住中国银行（14,000 股）和美的集团（400 股）。",
            "稳健偏好 93.5、FOMO 0、锚定 0：不追热点，也不越跌越买。",
            "唯一正收益 +1.84%，只碰银行、家电、封测这类看得懂的大蓝筹。",
        ],
        "gap": "巴菲特买的是“看懂的公司”；D 一部分卖出理由是“GPT 午间建议再减”“第二天很可能跌”——还停留在消息面，不是能力圈。",
        "rx": [
            "把“少动”升级成“看懂再动”：每只持仓写一张卡——买入逻辑、估值锚、卖出条件（公司变坏 / 太贵 / 逻辑破了），别让 GPT 和“明天可能跌”替你扣扳机。",
            "试仓可以变正仓，但要有依据：美的 400 股更像“感受市场”；逻辑够硬就按计划加，不够硬就别用仓位凑数。",
            "把不交易变成纪律：设固定检查日（比如每周只看一次），你的优势是坐得住，别被高频信息拉进交易节奏。",
        ],
        "table_extra": "另一面：芒格式等待",
        "table_rx": "写清买入逻辑与卖出条件，别让 GPT 替你扣扳机。",
    },
    "A": {
        "initials": "PL",
        "title": "生活选股侦察兵",
        "mirror": "彼得·林奇",
        "mirror_sub": "富达麦哲伦基金经理 · 从生活里选股 · 勤奋调研",
        "tags": ["换手 1.72x", "熟悉偏差 91.2", "31 笔"],
        "quote": "“买你了解的，了解你买的。”——彼得·林奇",
        "extra": "另一面镜子：比尔·米勒——逆势加仓的价值投资者，但人家有深度研究护体。",
        "like": [
            "茅台、格力、云南白药、中国银行、比亚迪：11 只股票大多是“生活里见过”的白马（熟悉偏差 91.2）。",
            "31 笔交易、1.72x 换手，愿意为研究素材试错，也愿意在白马之间切换。",
            "组合里既有稳健银行，也有消费、医药、制造，选股域很像林奇的“日常观察清单”。",
        ],
        "gap": "林奇做足功课后长期持有赢家；A 拿茅台 7 天就亏着卖（-5,566），格力 12 天赚 +2,890 就走，比亚迪、澳柯玛下跌后还补仓摊薄（锚定 40.8）。“买熟悉的”不等于“买懂了”。",
        "rx": [
            "“熟悉”过一道质检：买之前写三行——它靠什么赚钱？现在贵不贵？什么情况我会卖？熟悉度 91 分只说明你认识它，不说明它便宜。",
            "补仓前做“反向三问”：基本面变了吗？只是价格跌了？如果今天空仓我还会买吗？有一个“不”，就别用补仓摊低成本。",
            "给热点试错设“娱乐仓”上限：雪人集团投入 10.8 万（占初始资金 10.8%）、2 天亏 -3,940；这类仓位别超过 5%，并在买入当天写好止损条件。",
        ],
        "table_extra": "另一面：比尔·米勒（逆势加仓）",
        "table_rx": "先写买入逻辑和卖出条件，再谈补仓摊薄。",
    },
    "B": {
        "initials": "CW",
        "title": "高信念成长信徒",
        "mirror": "凯西·伍德（木头姐）",
        "mirror_sub": "ARK Invest · 高信念成长股 · 敢在回撤里扛",
        "tags": ["换手 0.89x", "锚定/补仓 52.0", "中际旭创 -3.35 万"],
        "quote": "风格签名：盯住五年后的创新，愿意为信念承受回撤。",
        "extra": "另一面镜子：比尔·阿克曼——集中持仓、敢重仓，但会公开认错并砍仓。",
        "like": [
            "重仓高信念成长股：中际旭创（AI 光模块）、兆易创新、科大讯飞、富瀚微、蓝思科技，同时用银行股压舱。",
            "中际旭创拿 26 天、投入 13.35 万，亏 -33,462，是最大单笔亏损；锚定/补仓 52.0，跌了更想“等回本”。",
            "23 笔里 21 笔带着情绪自评：12 笔“煎熬、自我怀疑”、9 笔“从恐慌到释然”——高信念和高波动同在。",
        ],
        "gap": "木头姐赌的是“五年后的创新”，有公开的研究框架；B 有时赌的是“它会涨回来”（处置效应：盈利卖得早、亏损拿得久）。ARK 分散在几十只创新股，B 更集中。",
        "rx": [
            "把“信念”改写成“可证伪的论点”：每只重仓股写 2 个验证指标（订单 / 毛利率 / 行业数据）+ 1 个反证信号；逻辑破了就减仓，这不叫背叛信仰。",
            "给补仓设 24 小时冷静期 + 单票上限：锚定 52.0，别让“摊低成本”变成条件反射；跌得越深，越先问“逻辑变了吗”。",
            "把“煎熬”当风控信号：如果一只票让你睡不好，先减到能睡着的仓位；同时警惕“从恐慌到释然”变成死扛的自我感动。",
        ],
        "table_extra": "另一面：比尔·阿克曼（集中+认错）",
        "table_rx": "把信念写成验证指标 + 反证信号，补仓先冷静 24 小时。",
    },
    "C": {
        "initials": "JL",
        "title": "有量化手速的手感派",
        "mirror": "杰西·利弗莫尔",
        "mirror_sub": "短线投机之王 · 追动量 · 大起大落",
        "tags": ["换手 13.76x", "107 笔", "熟悉偏差 100"],
        "quote": "“华尔街没有新鲜事，因为投机像山岳一样古老。”——利弗莫尔",
        "extra": "机构对照：文艺复兴科技（西蒙斯）——同样高频，但人家靠模型、纪律和风控赢。",
        "like": [
            "107 笔（占全组 63.7%）、换手 13.76x 全组最高；追涨/FOMO 56.1、熟悉偏差 100。",
            "1—4 天快进快出：紫竹高科、中煤能源、恩捷股份、粤桂股份……专挑当时最热的题材。",
            "敢重仓、敢追强势股，和利弗莫尔一样是典型的动量选手；紫竹高科一笔 -40,622、一笔 +26,568。",
        ],
        "gap": "利弗莫尔有“试仓—加仓—止损”的纪律，最终仍因仓位和情绪四起四落；C 的 107 笔里 98 笔情绪字段是“未逐笔记录”，连复盘都缺一块。有量化的手速，还没有量化的系统。",
        "rx": [
            "先做“记录员”再谈量化：每笔补上“买入理由 / 卖出条件 / 当时情绪”，把 98/107 的空白填上，再谈优化策略。",
            "给账户装“熔断器”：设单日亏损上限（例如 -1.5%）和单周上限（例如 -4%），触发就强制空仓一天——利弗莫尔的教训是“先活下来”。",
            "给熟票设冷却期：清仓后 3 个交易日内不回购，把“熟悉偏差 100”改成观察池；再做一次“降频实验”：最近 20 笔里如果只做 5 笔，结果会怎样？",
        ],
        "table_extra": "机构对照：文艺复兴（量化）",
        "table_rx": "补齐情绪记录，设亏损上限，熟票冷却 3 天。",
    },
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
.hall-hero {background: linear-gradient(135deg, #1E1B4B 0%, #6D28D9 55%, #C2410C 100%); color: #fff; border-radius: 22px; padding: 22px 26px; box-shadow: 0 10px 26px rgba(30,27,75,0.22);}
.hall-hero-title {font-size: 1.55rem; font-weight: 900; line-height: 1.3;}
.hall-hero-sub {font-size: 0.88rem; opacity: 0.92; margin-top: 6px; line-height: 1.6;}
.hall-card {background: #fff; border-radius: 20px; padding: 18px 20px 16px 22px; border: 1px solid #E5E7EB; box-shadow: 0 8px 22px rgba(15,23,42,0.07); position: relative; overflow: hidden; min-height: 840px;}
.hall-card::before {content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 6px; background: var(--c);}
.hall-top {display: flex; align-items: center; gap: 12px;}
.hall-badge {width: 54px; height: 54px; border-radius: 17px; display: flex; align-items: center; justify-content: center; font-weight: 900; color: #fff; font-size: 1.02rem; flex-shrink: 0; letter-spacing: -0.02em; box-shadow: 0 4px 10px rgba(15,23,42,0.16);}
.hall-persona {font-size: 0.72rem; color: #64748B; font-weight: 700;}
.hall-title {font-size: 1.12rem; font-weight: 900; color: #0F172A; line-height: 1.25;}
.hall-tags {margin-top: 10px;}
.hall-mirror {margin-top: 6px; background: var(--bg); border-radius: 14px; padding: 10px 12px;}
.hall-mirror-label {font-size: 0.64rem; color: #64748B; font-weight: 800; letter-spacing: 0.06em;}
.hall-mirror-name {font-size: 1.04rem; font-weight: 900; color: #0F172A; line-height: 1.3;}
.hall-mirror-sub {font-size: 0.72rem; color: #475569; margin-top: 2px;}
.hall-extra {font-size: 0.74rem; color: #475569; margin-top: 7px; line-height: 1.5;}
.hall-quote {font-size: 0.79rem; color: #475569; font-style: italic; margin: 9px 0 2px 0; line-height: 1.55;}
.hall-sec {font-size: 0.78rem; font-weight: 900; color: #163A5F; margin-top: 10px; letter-spacing: 0.02em;}
.hall-list {margin: 4px 0 0 0; padding-left: 18px; font-size: 0.80rem; color: #334155; line-height: 1.55;}
.hall-list li {margin-bottom: 3px;}
.hall-gap {background: #F8FAFC; border: 1px dashed #CBD5E1; border-radius: 10px; padding: 8px 10px; font-size: 0.77rem; color: #475569; line-height: 1.55; margin-top: 6px;}
.hall-rx {margin-top: 4px;}
.hall-rx-item {display: flex; gap: 7px; font-size: 0.79rem; color: #334155; line-height: 1.55; margin-top: 5px;}
.hall-rx-num {font-weight: 900; color: var(--c); flex-shrink: 0;}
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


def hall_card(acc):
    h = HALL[acc]
    p = PERSONA[acc]
    tags = "".join(f'<span class="chip">{html.escape(t)}</span>' for t in h["tags"])
    likes = "".join(f"<li>{html.escape(x)}</li>" for x in h["like"])
    rx = "".join(
        f'<div class="hall-rx-item"><span class="hall-rx-num">{i + 1}</span><span>{html.escape(x)}</span></div>'
        for i, x in enumerate(h["rx"])
    )
    return f"""
    <div class="hall-card" style="--c:{p['color']};--bg:{p['bg']};">
      <div class="hall-top">
        <div class="hall-badge" style="background:{p['color']};">{html.escape(h['initials'])}</div>
        <div>
          <div class="hall-persona">{p['emoji']} 账户 {acc} · {html.escape(p['name'])}</div>
          <div class="hall-title">{html.escape(h['title'])}</div>
        </div>
      </div>
      <div class="hall-tags">{tags}</div>
      <div class="hall-mirror">
        <div class="hall-mirror-label">名人镜像</div>
        <div class="hall-mirror-name">{html.escape(h['mirror'])}</div>
        <div class="hall-mirror-sub">{html.escape(h['mirror_sub'])}</div>
      </div>
      <div class="hall-extra">{html.escape(h['extra'])}</div>
      <div class="hall-quote">{html.escape(h['quote'])}</div>
      <div class="hall-sec">🔍 像在哪</div>
      <ul class="hall-list">{likes}</ul>
      <div class="hall-gap"><b>⚠️ 不像在哪：</b>{html.escape(h['gap'])}</div>
      <div class="hall-sec">💊 给你的投资处方</div>
      <div class="hall-rx">{rx}</div>
    </div>
    """


# ---------------- Sidebar ----------------
with st.sidebar:
    st.markdown("## 🧪 四账户行为显微镜")
    st.caption("行为金融学 · 炒股大赛小组项目")
    st.markdown("---")
    st.markdown("### 🎮 怎么玩")
    st.markdown("- 顶部胶囊选 **全部 / A / B / C / D**，下面卡片和图表会跟着高亮或过滤\n- 6 个 tab 随便点：总览、行为指纹、情绪 K 线、行为税单、四账户对比、投资名人堂\n- 行为税单可以勾选/取消场景，看“如果重来”；投资名人堂看四个账户像哪位投资名人、各自该改什么")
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

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["🏠 总览", "🧬 行为指纹", "📈 情绪 K 线", "🧾 行为税单", "🏆 四账户对比", "🌟 投资名人堂"])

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
    st.caption("事后视角、不是当时可预见；未扣费；仅用于行为讨论。选一个账户，看哪些交易如果重来会更好。")
    cf_default = selected if selected in A.ACCOUNTS else "A"
    cf_acc = st.pills("选一个账户生成税单", A.ACCOUNTS, default=cf_default, selection_mode="single", key="cf_account")
    if cf_acc is None:
        cf_acc = "A"
    actual_final = float(compare_accts.loc[cf_acc, "期末资产(元)"])
    cf_persona = PERSONA[cf_acc]
    selected_cf = []
    d_bill = None

    if cf_acc == "D":
        d_bill = A.d_tax_bill(trades, positions, prices)
        options = d_bill["options"]
        labels = [
            f"{o['name']}（{o['delta']:+,.0f} 元）" if o["delta"] else f"{o['name']}（基准，0 元）"
            for o in options
        ]
        st.markdown(f"""
        <div class="mini-card" style="border-left:5px solid {cf_persona['color']}; background:{cf_persona['bg']};">
          <div style="font-weight:800; color:#0F172A;">🧠 D 的补充 · 10 月买长电科技之前</div>
          <div style="font-size:0.84rem; color:#475569; line-height:1.6; margin-top:4px;">
          “我的 AI 辅助选股主要从公司基本面和新闻公告出发，目标是长期价值增长，不太盯盘，也不想追热门股；财报季报前 AI 会建议等公告出来再买。10 月买长电科技之前，我买的都是很稳健的股票，就想参与一下科技股的上涨——现在看还是追高了。比起成长股暴涨，我还是更喜欢长期持有稳定增长的股票。”
          </div>
        </div>
        """, unsafe_allow_html=True)
        choice = st.radio(
            "长电科技：两种“如果重来”互斥，选一种看看（不能相加）",
            labels, index=0, horizontal=True, key="cf_d_choice",
        )
        chosen = options[labels.index(choice)]
        scenarios = options
        if chosen["delta"] != 0:
            selected_cf = [chosen]
    else:
        scenarios = A.counterfactual_scenarios(prices, account=cf_acc, trades=trades, positions=positions)
        cols = st.columns(len(scenarios))
        for i, (col, s) in enumerate(zip(cols, scenarios)):
            with col:
                on = st.checkbox(f"{s['name']}", value=True, key=f"cf_{cf_acc}_{i}")
                st.caption(f"{s['delta']:+,.0f} 元")
                if on:
                    selected_cf.append(s)

    total_delta = sum(s["delta"] for s in selected_cf)
    m1, m2, m3 = st.columns(3)
    m1.metric(f"实际期末资产（{cf_acc}，元）", f"{actual_final:,.0f}")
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
              <div class="receipt-sub">账户 {cf_acc} · {html.escape(cf_persona['name'])} · 事后反事实 · 未扣费</div>
              {rows_html}
              <div class="receipt-total"><span>合计行为税</span><span>+{total_delta:,.0f}</span></div>
              <div class="receipt-foot">实际 {actual_final:,.0f} → 如果重来 {actual_final + total_delta:,.0f}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.info("当前选择没有可计入的行为税。换个场景，或切到 A / B / C 看看。")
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

    if cf_acc == "A":
        st.warning("注意：茅台“持有到 10/16 收盘 1329”是事后选择，不是当时能预见的；它的机会成本最大（约 +2.8 万），但雪人/比亚迪补仓才是当时更典型的可避免偏差。")
    elif cf_acc == "B":
        st.info("看 B 的税单：真正的大头是 10/16 追高中际旭创（-33,462）和兆易创新（-7,132）；中际旭创若死扛到 12/4 收盘 440 元，会再多亏约 11,988 元——11 月的卖出虽然偏晚，但比死扛好。另一类是“卖飞”赢家：富瀚微提前卖少赚约 1.2 万。")
    elif cf_acc == "C":
        st.warning("注意：C 为可见流水补录、部分持仓待核，未计费用；东山精密、恩捷股份等待核/未平仓持仓不纳入税单。从 12/4 收盘价看，C 的若干卖出反而避免了更大亏损（如领湃科技、慈文传媒、紫竹高科第一轮），税单主要来自追高买入。")
    elif cf_acc == "D":
        did_right = d_bill["did_right"]
        c1, c2 = st.columns(2)
        with c1:
            st.markdown(f"""
            <div class="mini-card" style="border-left:5px solid #16A34A; background:#F0FDF4;">
              <div style="font-weight:800; color:#0F172A;">✅ 有一笔做对了（不是行为税）</div>
              <div style="font-size:0.84rem; color:#475569; line-height:1.6; margin-top:4px;">{html.escape(did_right['desc'])}</div>
            </div>
            """, unsafe_allow_html=True)
        with c2:
            st.markdown(f"""
            <div class="mini-card" style="border-left:5px solid #94A3B8; background:#F8FAFC;">
              <div style="font-weight:800; color:#0F172A;">💡 D 的税单为什么这么小？</div>
              <div style="font-size:0.84rem; color:#475569; line-height:1.6; margin-top:4px;">7 笔交易、换手 0.23x：行为税只有 {d_bill['options'][0]['delta']:,.0f} 元。真正的代价是机会成本——只碰 3 只股票、美的 400 股只是试仓、没买到成长股；这些不在税单里。</div>
            </div>
            """, unsafe_allow_html=True)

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

# =========================================================
# Tab 6 投资名人堂
# =========================================================
with tab6:
    st.markdown("""
    <div class="hall-hero">
      <div class="hall-hero-title">🌟 投资名人堂：如果四个账户去参加 MBTI，会被认成谁？</div>
      <div class="hall-hero-sub">就像 MBTI 会给你匹配“同类型名人”，我们按行为风格给 4 个账户各找了一面名人镜子：比的是“怎么买、怎么拿、怎么卖”，不是谁赚得多，也不是谁更聪明。</div>
    </div>
    """, unsafe_allow_html=True)
    st.caption("仅针对本小组 4 个账户 · 名人是行为风格的类比，不代表能力或收益对等，也不表示任何名人认可；处方是课程讨论，不构成投资建议。")

    st.markdown('<div class="section-title">🎭 四账户的名人镜像</div>', unsafe_allow_html=True)
    row1 = st.columns(2, gap="medium")
    row2 = st.columns(2, gap="medium")
    for col, acc in zip([row1[0], row1[1], row2[0], row2[1]], A.ACCOUNTS):
        with col:
            st.markdown(hall_card(acc), unsafe_allow_html=True)

    st.markdown('<div class="section-title">🗺️ 气质地图：四种风格落在哪一格？</div>', unsafe_allow_html=True)
    short_mirror = {"A": "彼得·林奇", "B": "木头姐", "C": "利弗莫尔", "D": "巴菲特×芒格"}
    map_rows = []
    for acc in A.ACCOUNTS:
        map_rows.append({
            "账户": f"账户 {acc}",
            "换手率": float(turnover[acc]),
            "稳健偏好": float(scores_idx.loc[acc, "心理账户/稳健偏好"]),
            "交易笔数": int(compare_accts.loc[acc, "交易笔数"]),
            "名人镜像": HALL[acc]["mirror"],
            "人格": PERSONA[acc]["name"],
            "收益率": float(compare_accts.loc[acc, "总收益率"]),
            "短标签": f"{acc} · {short_mirror[acc]}",
        })
    map_df = pd.DataFrame(map_rows)
    fig_map = px.scatter(
        map_df, x="换手率", y="稳健偏好", size="交易笔数", color="账户",
        color_discrete_map={f"账户 {k}": v for k, v in ACC_COLORS.items()},
        text="短标签", hover_name="人格", size_max=58, log_x=True,
        hover_data={"账户": False, "短标签": False, "名人镜像": True, "换手率": ":.2f", "稳健偏好": ":.1f", "交易笔数": True, "收益率": ":+.2%"},
    )
    fig_map.update_traces(textposition="top center", textfont=dict(size=13, color="#0F172A"))
    fig_map.add_hline(y=50, line_dash="dot", line_color="#CBD5E1")
    fig_map.update_xaxes(
        title="换手率（倍，对数刻度）→ 交易越频繁",
        tickvals=[0.2, 0.5, 1, 2, 5, 10, 20],
        ticktext=["0.2x", "0.5x", "1x", "2x", "5x", "10x", "20x"],
    )
    fig_map.update_yaxes(title_text="", range=[-8, 122])
    for x, y, txt, xa in [
        (0.015, 0.985, "低换手 · 稳健派", "left"),
        (0.985, 0.985, "高换手 · 稳健派", "right"),
        (0.015, 0.015, "低换手 · 进攻/信念派", "left"),
        (0.985, 0.015, "高换手 · 进攻派", "right"),
    ]:
        fig_map.add_annotation(x=x, y=y, xref="paper", yref="paper", text=txt, showarrow=False,
                               xanchor=xa, yanchor="top" if y > 0.5 else "bottom",
                               font=dict(size=11, color="#94A3B8"))
    fig_map.update_layout(
        height=490, legend=dict(orientation="h", y=1.12, x=0.5, xanchor="center", title=""),
        margin=dict(l=55, r=25, t=55, b=15),
        font=dict(family="Microsoft YaHei, SimHei, sans-serif"),
    )
    st.plotly_chart(fig_map, width="stretch")
    st.caption("横轴 = 实际换手率（对数刻度）；纵轴 = 自建“稳健偏好”分；气泡大小 = 交易笔数。名人是贴在气泡上的风格标签，不是坐标上的真实人物。")

    st.markdown('<div class="section-title">📋 名人堂速查表</div>', unsafe_allow_html=True)
    hall_table = pd.DataFrame([
        {
            "账户与人格": f"{PERSONA[a]['emoji']} {a} · {PERSONA[a]['name']}",
            "名人镜像": HALL[a]["mirror"],
            "一句话处方": HALL[a]["table_rx"],
        }
        for a in A.ACCOUNTS
    ])
    st.dataframe(
        hall_table, hide_index=True, width="stretch",
        column_config={
            "账户与人格": st.column_config.TextColumn("账户与人格", width="medium"),
            "名人镜像": st.column_config.TextColumn("名人镜像", width="medium"),
            "一句话处方": st.column_config.TextColumn("一句话处方", width="large"),
        },
    )

    with st.expander("名人是怎么匹配的？（点击展开）"):
        st.markdown("""
- **按行为模式匹配，不按收益率匹配。** D 赚钱不等于 D 是巴菲特，C 亏钱也不等于 C 是利弗莫尔；我们看的是换手、持有期、补仓习惯、追涨倾向、选股域（消费白马 / 科技成长 / 题材小盘 / 银行家电）。
- **D → 巴菲特 × 芒格**：低换手、只碰能力圈内的大蓝筹、拿得住——但卖出理由里还残留“GPT 说”“明天可能跌”，所以是“迷你版”。
- **A → 彼得·林奇**：从生活里挑熟悉的白马（茅台、格力、云南白药、中国银行、比亚迪）；但林奇长期持有赢家，A 会 7 天卖掉茅台、越跌越补比亚迪——所以附赠“比尔·米勒”这面提醒镜。
- **B → 凯西·伍德（木头姐）**：重仓高信念成长股（AI、光模块、芯片），愿意在回撤里扛；但木头姐有“五年创新”的研究框架，B 的“等回本”更多是锚定——附赠“比尔·阿克曼”这面镜子：集中可以，但要敢认错。
- **C → 杰西·利弗莫尔 + 文艺复兴（对照）**：107 笔、换手 13.76x、追热点、快进快出，像利弗莫尔式的动量选手；但文艺复兴靠模型、纪律和风控，C 目前有量化的手速，还没有量化的系统。
- **数据边界**：C 为可见流水补录（部分情绪为“未逐笔记录”），D 仅 7 笔交易且部分期末浮盈原表未填；名言为流传版本或风格意译；所有处方仅用于行为金融学课程讨论。
        """)

st.markdown("---")
st.caption("数据来源：四账户持仓生命周期.xlsx ｜ 行情：腾讯证券前复权日线 ｜ 行为分数、名人镜像与反事实为课程展示用的探索性指标。")
