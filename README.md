# 四账户行为显微镜 · Streamlit 仪表盘

行为金融学炒股大赛小组项目：4 个账户、各 100 万、同一段行情（2026-09-13 至 12-05），用交互仪表盘展示行为差异。

## 一、文件结构

```
06_仪表盘/
├─ app.py                      # Streamlit 主程序（5 个 tab）
├─ analytics.py                # 数据加载、行为指纹、基准、反事实计算
├─ requirements.txt            # 部署依赖
├─ generate_qr.py              # 生成二维码
├─ .streamlit/config.toml      # 主题
└─ data/
   ├─ 四账户持仓生命周期.xlsx    # 四账户交易流水/持仓/对比
   └─ prices.csv               # 30 只股票 + 沪深300/上证的日线（前复权）
```

## 二、5 个页面

| Tab | 内容 | 交互 |
|---|---|---|
| 🏠 总览 | 小组 400 万、4 账户卡片（人格标签 + TOP 偏差）、vs 沪深300/上证、吃瓜结论 | 顶部胶囊选账户，卡片/柱状图高亮 |
| 🧬 行为指纹 | 4 账户 8 维热力图 + 雷达；锚定/补仓、损失厌恶、追涨/FOMO、过度自信、处置效应、行动偏见、心理账户、熟悉偏差 | 多选账户、悬停看分数、展开看算法 |
| 📈 情绪 K 线 | 选账户 + 选股票，K 线上标买卖点，颜色表示情绪；悬停看当时理由/现在回看 | 胶囊选账户 + 下拉选股 |
| 🧾 行为税单 | 账户 A 的 4 个“如果重来”场景：不买雪人、不补比亚迪、不恐慌卖茅台、不提前卖格力；小票 + 条形图 | 复选框勾选/取消 |
| 🏆 四账户对比 | 奖牌卡片 + 换手率 vs 收益率散点 + 四账户表；D 低换手正收益、C 高换手负收益 | 看表 + 图 |

## 三、本地运行（Windows）

```powershell
cd "D:\桌面\大三上学期\行为金融学\炒股大赛\06_仪表盘"
pip install -r requirements.txt
streamlit run app.py
```

浏览器会打开 `http://localhost:8501`。  
如果 8501 被占用：`streamlit run app.py --server.port 8502`。

## 四、部署到 Streamlit Cloud（扫码访问）

### 1. 推到 GitHub

在 `06_仪表盘` 目录打开 PowerShell：

```powershell
git init
git add .
git commit -m "四账户行为显微镜 dashboard"
git branch -M main
git remote add origin https://github.com/你的用户名/仓库名.git
git push -u origin main
```

> 也可以在 GitHub 网页新建仓库，然后 “Add file → Upload files”，把 `app.py`、`analytics.py`、`requirements.txt`、`generate_qr.py`、`.streamlit/config.toml`、`data/` 里的两个文件传上去。  
> 免费 Streamlit Cloud 通常需要 **public** 仓库；表格里只有账户 A/B/C/D 和交易数据，没有姓名学号，确认无敏感信息再公开。

### 2. Streamlit Cloud 部署

1. 打开 <https://share.streamlit.io>，用 GitHub 登录；
2. 点 **New app**；
3. Repository 选你的仓库，Branch 选 `main`，Main file path 填 `app.py`；
4. 点 **Deploy**，等 1—2 分钟；
5. 得到公开链接，例如 `https://xxx.streamlit.app`。

### 3. 生成二维码

```powershell
python generate_qr.py "https://xxx.streamlit.app"
```

会生成 `qr.png`。把 `qr.png` 放到 PPT 最后一页，手机扫码即可打开。

> 部署后先自己用手机扫一遍；如果打不开，检查仓库是否 public、`requirements.txt` 是否在根目录、`data/` 是否一起上传。

## 五、数据与口径

- 交易：`四账户持仓生命周期.xlsx` 的 `交易流水`（168 笔）+ `持仓生命周期`（36 个持仓）。
- 期末资产/收益：`四账户对比` / `小组组合`（A 991,000 / -0.90%；B 963,700 / -3.63%；C 902,778.89 / -9.72%；D 1,018,400 / +1.84%；小组合计 3,875,878.89 / -3.10%）。
- 行情：腾讯证券前复权日线，2026-07-01 至 2026-12-04；30 只股票 + 沪深300/上证。
- 基准：沪深300 2026-09-11 至 12-04 约 **-11.18%**；上证约 **-6.93%**。
- 行为分数：自建探索性指标（0—100），用于组内对比；不是学术量表；N=4，不做统计推断。
- 反事实：以账户 A 为例，事后视角，不是当时可预见；未扣费；茅台“持有到 10/16 收盘 1329”的机会成本约 +2.8 万，是事后反事实，雪人/比亚迪补仓是当时更典型的可避免偏差。
- 委托时间：夜单/盘前单按同花顺显示的委托时间；实际成交在下个交易时段。
- C 账户为可见流水补录，部分月份/持仓为推算（见工作簿 `C合并核对`）；C/D 的情绪字段部分为“未记录”，情绪 K 线里显示为灰点。
- 账户 A 的期末资产按 App 官方 -0.90%（991,000）；B/C/D 按工作簿 `四账户对比`。

## 六、录屏/展示建议

- 浏览器提前打开 `http://localhost:8501`（或部署链接），隐藏书签栏，缩放 125%—150%；
- 录屏顺序：总览 → 行为指纹 → 情绪 K 线（选雪人或比亚迪）→ 反事实实验室（全选，再取消一两个）→ 四账户对比；
- 所有数据已加载好，不要现场改 Excel/重跑代码；
- 准备一段 30—60 秒的仪表盘录屏，嵌进 PPT 作为备份；现场（腾讯会议共享）切浏览器演示；
- 最后一页放二维码 + 一句“扫码体验”。

## 七、常见问题

- `ModuleNotFoundError: streamlit/plotly`：`pip install -r requirements.txt`。
- 页面空白/报错：看终端日志；确认 `data/四账户持仓生命周期.xlsx`、`data/prices.csv` 在 `data/` 下。
- 情绪 K 线选到没有行情的股票：换一只股票；当前 30 只股票都已有行情。
- 二维码扫不开：确认链接是 `https://` 公网地址，不是 `localhost`。
