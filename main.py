import os
import glob
import html
import random
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime, timedelta

# ===================== 页面基础配置 =====================
st.set_page_config(page_title="好博多站点投注监控驾驶舱", page_icon="📊",
                   layout="wide", initial_sidebar_state="expanded")

# ===================== 深色主题 =====================
st.markdown("""
<style>
html, body, .stApp {background-color:#0B0E14 !important; color:#F0F6FC !important;}
div[data-testid="stMetric"] {background:#151B26; border-radius:12px; padding:20px 18px !important;
    border:1px solid #2D3748; box-shadow:0 2px 8px rgba(0,0,0,.3);}
div[data-testid="stMetric"]:hover {border-color:#388BFD; transition:border-color .3s;}
div[data-testid="stMetric"] label {font-size:15px !important; color:#94A3B8 !important;}
div[data-testid="stMetricValue"] {font-size:28px !important; font-weight:800 !important; color:#FFF !important;}
div[data-testid="stMetricDelta"] {font-size:14px !important; font-weight:600;}
h1, h2, h3 {color:#FFF !important;}
header[data-testid="stHeader"] {background-color:#0B0E14 !important;}
header[data-testid="stHeader"] button, header[data-testid="stHeader"] button * {color:#94A3B8 !important;}
[data-testid="stAppDeployButton"] {display:none !important;}
[data-testid="stWidgetLabel"] p, [data-testid="stRadio"] label p, [data-testid="stSidebar"] p,
[data-testid="stMarkdownContainer"] p {color:#F0F6FC !important;}
[data-testid="stCaptionContainer"] p, [data-testid="stMetricLabel"] p {color:#CBD5E1 !important;}
[data-testid="stTextInput"] input, [data-baseweb="input"], [data-baseweb="select"] > div,
[data-testid="stButton"] button, [data-testid="stExpander"] summary,
[data-testid="stFileUploader"] section, [data-testid="stFileUploader"] section button
    {background-color:#1E2635 !important; color:#F0F6FC !important; border-color:#475569 !important;}
[data-testid="stFileUploader"] small, [data-testid="stFileUploaderFileName"] {color:#CBD5E1 !important;}
[data-testid="stSidebar"], [data-testid="stSidebar"] > div, [data-testid="stSidebarContent"]
    {background-color:#131822 !important;}
[data-testid="stSidebar"] hr {border-color:#334155 !important;}
[data-testid="stSidebar"] button, [data-testid="stSidebar"] [data-testid="stIconMaterial"] {color:#F0F6FC !important;}
[data-testid="stMultiSelect"] [data-baseweb="select"] input, div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] li {background-color:#1E2635 !important; color:#F0F6FC !important;}
[data-testid="stMultiSelect"] svg {fill:#CBD5E1 !important;}

/* 压缩顶部空白 */
[data-testid="stMainBlockContainer"], .block-container {padding-top:3.5rem !important;}
[data-testid="stElementContainer"]:has(style),
[data-testid="stElementContainer"]:has(.snow) {position:absolute; height:0;}
/* 压缩侧边栏顶部空白 */
[data-testid="stSidebarHeader"] {height:2.5rem !important; min-height:0 !important;
    padding-top:.5rem !important; padding-bottom:0 !important; margin-bottom:0 !important;}
[data-testid="stSidebarUserContent"] {padding-top:0 !important;}
/* 筛选框：深色底 + 蓝色标签（同时兼容新旧版 Streamlit） */
[data-testid="stMultiSelect"] [role="group"][data-rac], [data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] [role="group"] {background:#1A2130 !important; border:1px solid #2D3748 !important;}
[data-testid="stMultiSelectTagsContainer"], [data-testid="stMultiSelectTagsContainer"] > span,
[data-testid="stMultiSelect"] input, [data-testid="stSelectbox"] input
    {background:transparent !important; color:#F0F6FC !important;}
[data-testid="stMultiSelect"] [data-tag], [data-testid="stMultiSelect"] [data-baseweb="tag"]
    {background:#1D3557 !important; border:1px solid #2F5C99 !important; border-radius:6px !important;}
[data-testid="stMultiSelect"] [data-tag] *, [data-testid="stMultiSelect"] [data-baseweb="tag"] *
    {color:#CFE3FF !important; background:transparent !important;}
[data-testid="stMultiSelect"] button, [data-testid="stSelectbox"] button
    {background:transparent !important; color:#94A3B8 !important;}
/* 指标小标签、单选按钮 */
[data-testid="stMetricDelta"] {background:#12301F !important; color:#56D364 !important;}
[data-testid="stMetricDelta"] * {color:#56D364 !important; white-space:normal !important;
    overflow:visible !important; text-overflow:clip !important;}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * {font-size:clamp(18px,1.8vw,28px) !important;}
[data-testid="stRadio"] label:has(input:checked) > div:first-child,
[data-testid="stRadio"] label:has(input:checked) > div > div:first-child:not(:has(p)) {background-color:#388BFD !important;}
/* 上传框提示文字 */
[data-testid="stFileUploaderDropzoneInstructions"] * {color:#CBD5E1 !important;}

/* 明细滚动表格 */
.roll table {width:100%; table-layout:fixed; border-collapse:collapse; margin:0; font-size:14px;}
.roll th, .roll td {height:36px; padding:0 8px; border:0 !important; border-bottom:1px solid #263040 !important;
    white-space:nowrap; overflow:hidden; text-overflow:ellipsis; text-align:left;}
.roll th {background:#1E2635; color:#94A3B8;}
.roll-view {height:360px; overflow:hidden;}
.roll-body {animation:roll-up linear infinite;}
.roll-view:hover .roll-body {animation-play-state:paused;}
@keyframes roll-up {to {transform:translateY(-50%);}}

/* 流光标题 */
.hbd-title {font-size:2.6rem; font-weight:800; line-height:1.4;}
.hbd-icon {display:inline-block; margin-right:12px; animation:hbd-bounce 1.6s ease-in-out infinite;}
.hbd-text {background:linear-gradient(90deg,#FFF,#388BFD,#A371F7,#56D4DD,#FFF);
    background-size:200% auto; -webkit-background-clip:text; background-clip:text;
    -webkit-text-fill-color:transparent; animation:hbd-flow 4s linear infinite;}
@keyframes hbd-flow {to {background-position:-200% center;}}
@keyframes hbd-bounce {50% {transform:translateY(-6px);}}
</style>
""", unsafe_allow_html=True)


# ===================== 雪花飘落效果 =====================
def add_snow(count=110):
    rnd = random.Random(7)
    flakes = []
    for _ in range(count):
        depth = rnd.random() ** 1.6  # 0=远处，1=近处
        size = 2 + depth * 4
        opacity = 0.25 + depth * 0.55
        fall = 30 - depth * 17 + rnd.uniform(-2, 2)
        sway = 8 + depth * 22
        sway_time = rnd.uniform(2.5, 5.5)
        flakes.append(
            f'<div class="snow" style="left:{rnd.uniform(0, 100):.2f}%;'
            f'animation-duration:{fall:.1f}s;animation-delay:-{rnd.uniform(0, fall):.1f}s;">'
            f'<span style="width:{size:.1f}px;height:{size:.1f}px;opacity:{opacity:.2f};'
            f'--sway:{sway:.0f}px;animation-duration:{sway_time:.1f}s;'
            f'animation-delay:-{rnd.uniform(0, sway_time):.1f}s;"></span></div>'
        )
    css = (
        '<style>'
        '.snow{position:fixed;top:-10px;pointer-events:none;z-index:999999;'
        'animation:snow-fall linear infinite;}'
        '.snow span{display:block;border-radius:50%;background:#FFF;'
        'animation:snow-sway ease-in-out infinite alternate;}'
        '@keyframes snow-fall{from{transform:translateY(0);}to{transform:translateY(105vh);}}'
        '@keyframes snow-sway{from{transform:translateX(calc(var(--sway) * -1));}'
        'to{transform:translateX(var(--sway));}}'
        '</style>'
    )
    st.markdown(css + ''.join(flakes), unsafe_allow_html=True)


add_snow()


def rolling_table(data, seconds_per_row=1.2):
    """明细表自动向上循环滚动，鼠标悬停时暂停。"""
    def row(values, tag="td"):
        return "<tr>" + "".join(f"<{tag}>{html.escape(str(v))}</{tag}>" for v in values) + "</tr>"

    body = "".join(row(r) for r in data.itertuples(index=False))
    # 内容放两份，滚到一半时正好接回开头
    st.markdown(
        f'<div class="roll"><table>{row(data.columns, "th")}</table><div class="roll-view">'
        f'<div class="roll-body" style="animation-duration:{len(data) * seconds_per_row:.0f}s">'
        f'<table>{body}{body}</table></div></div></div>', unsafe_allow_html=True)


def animated_title(text):
    st.markdown(f'<div class="hbd-title"><span class="hbd-icon">📊</span>'
                f'<span class="hbd-text">{text}</span></div>', unsafe_allow_html=True)


# ===================== 配色定义 =====================
DARK_BG = "#151B26"
GRID_COLOR = "#263040"
TEXT_COLOR = "#E2E8F0"
PALETTE = ["#388BFD", "#3FB950", "#A371F7", "#F78166", "#E3B341", "#56D4DD", "#DB61A2"]


def style_fig(fig, height=350):
    fig.update_layout(height=height, paper_bgcolor=DARK_BG, plot_bgcolor=DARK_BG,
                      font=dict(color=TEXT_COLOR, size=13), legend_font_color=TEXT_COLOR,
                      margin=dict(l=20, r=20, t=50, b=20))
    fig.update_xaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR,
                     tickfont_color=TEXT_COLOR, title_font_color=TEXT_COLOR)
    fig.update_yaxes(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR,
                     tickfont_color=TEXT_COLOR, title_font_color=TEXT_COLOR)
    # 自动为坐标轴文字留出空间，避免标题和刻度重叠
    fig.update_xaxes(automargin=True, title_standoff=12)
    fig.update_yaxes(automargin=True, title_standoff=12)
    return fig


def show(fig, height=350):
    st.plotly_chart(style_fig(fig, height), use_container_width=True, theme=None)


# ===================== 上传 Excel 生成新看板 =====================
def upload_view(file):
    animated_title("Excel 自动看板")
    try:
        book = pd.ExcelFile(file)
        sheet = st.selectbox("选择工作表", book.sheet_names)
        data = book.parse(sheet).dropna(how="all").dropna(axis=1, how="all")
    except Exception as e:
        st.error(f"读取失败：{e}")
        return
    if data.empty:
        st.warning("这个工作表里没有数据")
        return
    data.columns = data.columns.astype(str)

    for col in data.columns:
        if "时间" in col or "日期" in col:
            parsed = pd.to_datetime(data[col], errors="coerce")
            if parsed.notna().mean() > 0.8:
                data[col] = parsed

    date_cols = list(data.select_dtypes(include=["datetime"]).columns)
    num_cols = [c for c in data.select_dtypes(include="number").columns
                if not any(w in c for w in ("账号", "编号", "单号", "ID", "id"))]
    cat_cols = [c for c in data.columns
                if c not in num_cols + date_cols and 1 < data[c].nunique() <= 50]

    cards = st.columns(min(len(num_cols), 4) + 1)
    cards[0].metric("记录数", f"{len(data):,}")
    for card, col in zip(cards[1:], num_cols[:4]):
        card.metric(f"{col}合计", f"{data[col].sum():,.0f}")

    if num_cols:
        value = st.selectbox("分析指标", num_cols)
        if date_cols:
            t = date_cols[0]
            valid = data.dropna(subset=[t])
            span = valid[t].max() - valid[t].min()
            freq = "1h" if span <= pd.Timedelta(days=2) else "1D"
            trend = valid.set_index(t)[value].resample(freq).sum().reset_index()
            st.subheader(f"{value}趋势")
            show(px.line(trend, x=t, y=value, markers=True))
        boxes = st.columns(2)
        for i, cat in enumerate(cat_cols[:4]):
            top = data.groupby(cat)[value].sum().nlargest(10).reset_index()
            with boxes[i % 2]:
                st.subheader(f"按{cat}统计{value}（前10）")
                show(px.bar(top, x=cat, y=value))
    else:
        st.warning("表格里没有可汇总的数字列，只显示明细")

    with st.expander("📋 查看明细数据（前 200 行）"):
        st.dataframe(data.head(200), use_container_width=True)


with st.sidebar:
    uploaded = st.file_uploader("📁 上传 Excel 生成新看板", type=["xlsx", "xls"])
if uploaded is not None:
    upload_view(uploaded)
    st.stop()  # 上传后不再渲染原驾驶舱


# ===================== 数据加载层（带缓存） =====================
@st.cache_data(ttl=300)
def generate_demo_data(n_rows=3500):
    np.random.seed(42)
    sites = ['旗舰主站', '亚太国际站', '欧洲精品站', 'VIP尊享站']
    venues = ['体育', '电竞', '真人', '电子', '棋牌', '彩票', '捕鱼']
    leagues = ['英超', '西甲', '德甲', '意甲', '欧冠', 'NBA', 'CBA', 'LPL']
    now = datetime.now()

    bets = np.round(np.random.lognormal(5.8, 1.1, n_rows), 2)
    valid_bets = np.round(bets * np.random.uniform(0.88, 1.0, n_rows), 2)
    # 负值为平台赢，正值为会员赢
    win_loss = np.round(valid_bets * np.random.normal(-0.045, 0.35, n_rows), 2)

    return pd.DataFrame({
        '站点': np.random.choice(sites, n_rows, p=[0.42, 0.28, 0.18, 0.12]),
        '会员账号': [f"user_{np.random.randint(10000, 12500)}" for _ in range(n_rows)],
        '场馆名称': np.random.choice(venues, n_rows, p=[0.35, 0.15, 0.22, 0.14, 0.06, 0.05, 0.03]),
        '投注额': bets,
        '有效投注': valid_bets,
        '会员输赢': win_loss,
        '投注时间': pd.to_datetime([now - timedelta(minutes=np.random.randint(1, 1440)) for _ in range(n_rows)]),
        '联赛名称': np.random.choice(leagues + ['其他'], n_rows),
        '早盘/滚球': np.random.choice(['早盘', '滚球', '实时局'], n_rows),
    })


@st.cache_data(ttl=60)
def load_excel_data(folder_path):
    required_cols = {'站点', '会员账号', '场馆名称', '投注额', '有效投注', '会员输赢', '投注时间', '联赛名称', '早盘/滚球'}
    files = glob.glob(os.path.join(folder_path, "*.xlsx")) + glob.glob(os.path.join(folder_path, "*.xls"))
    if not files:
        return None, "目录下未找到 Excel 文件"

    df_list = []
    for f in files:
        try:
            temp_df = pd.read_excel(f)
            if required_cols.issubset(set(temp_df.columns)):
                temp_df['投注时间'] = pd.to_datetime(temp_df['投注时间'])
                df_list.append(temp_df)
        except Exception:
            continue

    if not df_list:
        return None, "找到 Excel 文件，但缺少必要字段列"
    return pd.concat(df_list, ignore_index=True), None


# ===================== 侧边栏控制面板 =====================
with st.sidebar:
    st.header("🎛️ 驾驶舱控制台")
    data_source = st.radio("数据源模式", ["自动读取本地导出 Excel", "内置仿真数据预览"], index=1)
    data_dir = st.text_input("Excel 扫描目录", value=".")

    if st.button("🔄 立即刷新数据", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.divider()

    is_demo = True
    if data_source == "自动读取本地导出 Excel":
        df_real, err_msg = load_excel_data(data_dir)
        if df_real is not None:
            df = df_real
            is_demo = False
        else:
            st.warning(f"⚠️ {err_msg}，已自动回退至仿真数据。")
            df = generate_demo_data()
    else:
        df = generate_demo_data()

    st.subheader("🔍 多维下钻筛选")
    all_sites = sorted(df['站点'].dropna().unique())
    sel_sites = st.multiselect("选择站点", all_sites, default=all_sites)
    all_venues = sorted(df['场馆名称'].dropna().unique())
    sel_venues = st.multiselect("选择场馆类型", all_venues, default=all_venues)
    all_stages = sorted(df['早盘/滚球'].dropna().unique())
    sel_stages = st.multiselect("早盘/滚球阶段", all_stages, default=all_stages)

# ===================== 数据过滤 =====================
df_filtered = df[
    df['站点'].isin(sel_sites) &
    df['场馆名称'].isin(sel_venues) &
    df['早盘/滚球'].isin(sel_stages)
].copy()

if df_filtered.empty:
    st.warning("⚠️ 当前筛选条件下无数据，请调整左侧筛选条件")
    st.stop()

# ===================== 页面标题 =====================
animated_title("好博多站点投注监控驾驶舱")
mode_label = "🟡 仿真演示数据" if is_demo else f"🟢 本地实盘报表 ({data_dir})"
st.caption(f"{mode_label}  |  数据更新时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
st.divider()

# ===================== KPI指标卡片 =====================
st.markdown("### 📈 核心数据概览")
col1, col2, col3, col4, col5 = st.columns(5)

total_valid = df_filtered['有效投注'].sum()
ggr = -df_filtered['会员输赢'].sum()
hold_rate = (ggr / total_valid * 100) if total_valid > 0 else 0
user_count = df_filtered['会员账号'].nunique()
order_count = len(df_filtered)
arpu = total_valid / user_count if user_count > 0 else 0

col1.metric("💰 有效投注总额", f"¥{total_valid:,.0f}", f"总注单 {order_count:,} 笔")
col2.metric("📈 平台毛利 (GGR)", f"¥{ggr:,.0f}", f"杀率 {hold_rate:.2f}%")
col3.metric("👥 活跃投注人数", f"{user_count:,}", f"人均有效 ¥{arpu:,.0f}")
col4.metric("📝 笔均投注额", f"¥{(total_valid / order_count if order_count else 0):,.0f}")
col5.metric("🏢 覆盖站点数", f"{df_filtered['站点'].nunique()} / {len(all_sites)}")

st.divider()

# ===================== 图表区域 =====================
r1_col1, r1_col2 = st.columns([2, 1])

with r1_col1:
    st.markdown("### ⏱️ 24小时投注与盈亏趋势")
    df_hour = df_filtered.set_index('投注时间').resample('1h').agg({
        '有效投注': 'sum',
        '会员输赢': lambda x: -x.sum()
    }).reset_index()
    df_hour.columns = ['时间', '有效投注', '平台盈亏']
    bar_colors = ['#3FB950' if val >= 0 else '#F85149' for val in df_hour['平台盈亏']]

    fig_trend = go.Figure()
    fig_trend.add_trace(go.Scatter(x=df_hour['时间'], y=df_hour['有效投注'], name='有效投注',
                                   mode='lines+markers', line=dict(color='#388BFD', width=3)))
    fig_trend.add_trace(go.Bar(x=df_hour['时间'], y=df_hour['平台盈亏'], name='平台盈亏',
                               marker_color=bar_colors, opacity=0.7, yaxis='y2'))
    fig_trend.update_layout(
        yaxis=dict(title='有效投注 (¥)', showgrid=True),
        yaxis2=dict(title='平台盈亏 (¥)', overlaying='y', side='right', showgrid=False),
        legend=dict(orientation='h', y=1.12),
        hovermode="x unified"
    )
    show(fig_trend, 360)

with r1_col2:
    st.markdown("### 🎯 场馆有效投注占比")
    df_venue = df_filtered.groupby('场馆名称')['有效投注'].sum().reset_index()
    fig_pie = px.pie(df_venue, values='有效投注', names='场馆名称',
                     hole=0.52, color_discrete_sequence=PALETTE)
    fig_pie.update_traces(textposition='inside', textinfo='percent+label')
    fig_pie.update_layout(legend=dict(orientation='h', x=0.5, xanchor='center', y=-0.05, yanchor='top'))
    show(fig_pie, 360)

st.divider()

r2_col1, r2_col2 = st.columns(2)

with r2_col1:
    st.markdown("### 🏢 各站点业绩对比")
    df_site = df_filtered.groupby('站点').agg({
        '有效投注': 'sum',
        '会员输赢': lambda x: -x.sum()
    }).reset_index()
    df_site.columns = ['站点', '有效投注', '平台盈亏']
    fig_bar = px.bar(df_site, x='站点', y=['有效投注', '平台盈亏'], barmode='group',
                     color_discrete_map={'有效投注': '#388BFD', '平台盈亏': '#3FB950'})
    fig_bar.update_layout(yaxis_title='金额 (¥)', xaxis_title=None,
                          legend=dict(title_text='', orientation='h', y=1.02, yanchor='bottom'))
    show(fig_bar, 330)

with r2_col2:
    st.markdown("### 🏆 热门联赛投注 Top 8")
    df_league = df_filtered.groupby('联赛名称')['有效投注'].sum().nlargest(8).sort_values().reset_index()
    fig_league = px.bar(df_league, x='有效投注', y='联赛名称', orientation='h',
                        color='有效投注', color_continuous_scale=['#388BFD', '#A371F7'])
    fig_league.update_layout(showlegend=False, coloraxis_showscale=False, yaxis_title=None)
    show(fig_league, 330)

st.divider()

# 数据预览区
with st.expander("📋 查看明细数据与异常监控"):
    latest = df_filtered.sort_values('投注时间', ascending=False).head(50).copy()
    latest['投注时间'] = latest['投注时间'].dt.strftime('%m-%d %H:%M:%S')
    if len(latest) > 10:
        rolling_table(latest)
    else:
        st.dataframe(latest, use_container_width=True)
    st.caption(f"当前筛选共 {len(df_filtered):,} 条记录")
