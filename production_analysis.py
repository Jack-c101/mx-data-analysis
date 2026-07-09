"""生产入库产能多维度分析"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import numpy as np
from datetime import datetime

# ---- 配置 ----
DATA_PATH = r"d:\datatest\KD_生产入库单_2025V2.0.xlsx"
OUTPUT_DIR = r"d:\datatest\analysis\charts"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 中文字体 — 必须在 seaborn set_style 之后设置，否则会被覆盖
import matplotlib.font_manager as fm
sns.set_style("whitegrid")
fm._load_fontmanager(try_read_cache=False)
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'STKaiti', 'STSong', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


# ---- 数据加载 ----
def load_data():
    df = pd.read_excel(DATA_PATH)
    df['日期'] = pd.to_datetime(df['日期'])
    df['生产日期'] = pd.to_datetime(df['生产日期'], errors='coerce')
    df['年'] = df['日期'].dt.year
    df['月'] = df['日期'].dt.month
    df['年月'] = df['日期'].dt.to_period('M')
    return df


# ---- 月度入库趋势 ----
def monthly_trend(df):
    monthly = df.groupby('年月').agg(
        应收数量=('应收数量', 'sum'),
        实收数量=('实收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index()
    monthly['年月_str'] = monthly['年月'].astype(str)
    monthly['完成率'] = (monthly['实收数量'] / monthly['应收数量'] * 100).round(1)

    fig, axes = plt.subplots(2, 1, figsize=(16, 10))

    # 图1: 分组柱状图
    ax1 = axes[0]
    x = range(len(monthly))
    width = 0.35
    bars1 = ax1.bar([i - width/2 for i in x], monthly['应收数量'] / 1e4, width,
                     label='应收数量(万)', color='#7EB9DE', alpha=0.85)
    bars2 = ax1.bar([i + width/2 for i in x], monthly['实收数量'] / 1e4, width,
                     label='实收数量(万)', color='#E8734A', alpha=0.85)
    ax1.set_xticks(x)
    ax1.set_xticklabels(monthly['年月_str'], rotation=45, ha='right', fontsize=9)
    ax1.set_ylabel('数量 (万 平方米)', fontsize=12)
    ax1.set_title('月度生产入库趋势 (2025-01 ~ 2026-07)', fontsize=15, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=10)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))

    # 数值标签 (实收)
    for bar in bars2:
        h = bar.get_height()
        if h > 0:
            ax1.text(bar.get_x() + bar.get_width()/2, h + 5, f'{h:,.0f}',
                    ha='center', va='bottom', fontsize=7)

    # 图2: 完成率趋势
    ax2 = axes[1]
    ax2.plot(monthly['年月_str'], monthly['完成率'], 'o-', color='#2E86AB',
             linewidth=2, markersize=6)
    ax2.fill_between(range(len(monthly)), monthly['完成率'], alpha=0.15, color='#2E86AB')
    ax2.set_xticklabels(monthly['年月_str'], rotation=45, ha='right', fontsize=9)
    ax2.set_ylabel('完成率 (%)', fontsize=12)
    ax2.set_title('月度完成率趋势', fontsize=14, fontweight='bold')
    ax2.set_ylim(0, max(monthly['完成率']) * 1.2)
    for i, v in enumerate(monthly['完成率']):
        ax2.text(i, v + 0.3, f'{v}%', ha='center', fontsize=8)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'monthly_trend.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")
    return monthly


# ---- 产线产能分析 ----
def production_line_analysis(df):
    line_total = df.groupby('生产车间').agg(
        实收数量=('实收数量', 'sum'),
        应收数量=('应收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index()
    line_total['完成率'] = (line_total['实收数量'] / line_total['应收数量'] * 100).round(1)
    line_total = line_total.sort_values('实收数量', ascending=True)

    fig, axes = plt.subplots(1, 2, figsize=(18, 10))

    # 左边: 横向柱状图 - 实收数量排名
    ax1 = axes[0]
    colors = plt.cm.RdYlGn(np.linspace(0.2, 0.9, len(line_total)))
    bars = ax1.barh(range(len(line_total)), line_total['实收数量'] / 1e4, color=colors)
    ax1.set_yticks(range(len(line_total)))
    ax1.set_yticklabels(line_total['生产车间'], fontsize=9)
    ax1.set_xlabel('实收数量 (万 平方米)', fontsize=11)
    ax1.set_title('各产线入库产能排名', fontsize=14, fontweight='bold')
    for i, (bar, v) in enumerate(zip(bars, line_total['实收数量'] / 1e4)):
        ax1.text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2,
                f'{v:,.0f}万', va='center', fontsize=8)

    # 右边: 完成率对比
    ax2 = axes[1]
    line_total_sorted = line_total.sort_values('完成率', ascending=True)
    colors2 = plt.cm.RdYlGn(np.linspace(0.2, 0.9, len(line_total_sorted)))
    bars2 = ax2.barh(range(len(line_total_sorted)), line_total_sorted['完成率'], color=colors2)
    ax2.set_yticks(range(len(line_total_sorted)))
    ax2.set_yticklabels(line_total_sorted['生产车间'], fontsize=9)
    ax2.set_xlabel('完成率 (%)', fontsize=11)
    ax2.set_title('各产线完成率对比', fontsize=14, fontweight='bold')
    for i, (bar, v) in enumerate(zip(bars2, line_total_sorted['完成率'])):
        ax2.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height()/2,
                f'{v}%', va='center', fontsize=8)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'production_line.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)

    # Top 8 产线月度趋势
    top_lines = line_total.sort_values('实收数量', ascending=False).head(8)['生产车间'].tolist()
    line_monthly = df[df['生产车间'].isin(top_lines)].groupby(['年月', '生产车间'])['实收数量'].sum().unstack(fill_value=0)

    fig2, ax = plt.subplots(figsize=(16, 7))
    for line in top_lines:
        if line in line_monthly.columns:
            ax.plot(line_monthly.index.astype(str), line_monthly[line] / 1e4,
                   marker='o', linewidth=1.8, label=line, markersize=4)
    ax.set_xticklabels(line_monthly.index.astype(str), rotation=45, ha='right', fontsize=8)
    ax.set_ylabel('实收数量 (万 平方米)', fontsize=11)
    ax.set_title('Top 8 产线月度入库趋势', fontsize=14, fontweight='bold')
    ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=9)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))

    plt.tight_layout()
    path2 = os.path.join(OUTPUT_DIR, 'top_lines_monthly.png')
    fig2.savefig(path2, dpi=150, bbox_inches='tight')
    plt.close(fig2)
    print(f"  Saved: {path}")
    print(f"  Saved: {path2}")
    return line_total, line_monthly


# ---- 物料品类分析 ----
def material_analysis(df):
    mat_total = df.groupby('物料名称').agg(
        实收数量=('实收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index().sort_values('实收数量', ascending=False)

    top10 = mat_total.head(10)
    other = mat_total.iloc[10:]['实收数量'].sum()
    top10_with_other = pd.concat([
        top10,
        pd.DataFrame([{'物料名称': '其他', '实收数量': other, '单据数': mat_total.iloc[10:]['单据数'].sum()}])
    ])

    fig, axes = plt.subplots(1, 2, figsize=(18, 8))

    # 饼图
    colors_cat = plt.cm.Set3(np.linspace(0, 1, len(top10_with_other)))
    wedges, texts, autotexts = axes[0].pie(
        top10_with_other['实收数量'], labels=top10_with_other['物料名称'],
        autopct='%1.1f%%', colors=colors_cat, startangle=140,
        textprops={'fontsize': 9}
    )
    axes[0].set_title('物料品类入库占比', fontsize=14, fontweight='bold')

    # 柱状图
    bars = axes[1].barh(range(len(top10)), top10['实收数量'] / 1e4,
                        color=plt.cm.Blues(np.linspace(0.4, 0.9, len(top10))))
    axes[1].set_yticks(range(len(top10)))
    axes[1].set_yticklabels(top10['物料名称'], fontsize=9)
    axes[1].invert_yaxis()
    axes[1].set_xlabel('实收数量 (万 平方米)', fontsize=11)
    axes[1].set_title('Top 10 物料品类入库量', fontsize=14, fontweight='bold')
    for bar, v in zip(bars, top10['实收数量'] / 1e4):
        axes[1].text(bar.get_width() + 3, bar.get_y() + bar.get_height()/2,
                    f'{v:,.0f}万', va='center', fontsize=8)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'material_analysis.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")
    return mat_total


# ---- 仓库分布分析 ----
def warehouse_analysis(df):
    wh_total = df.groupby('仓库').agg(
        实收数量=('实收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index().sort_values('实收数量', ascending=False)

    fig, ax = plt.subplots(figsize=(14, 8))
    colors = plt.cm.Paired(np.linspace(0, 1, len(wh_total)))
    wedges, texts, autotexts = ax.pie(
        wh_total['实收数量'], labels=wh_total['仓库'],
        autopct='%1.1f%%', colors=colors, startangle=140,
        textprops={'fontsize': 9}
    )
    for autotext in autotexts:
        autotext.set_fontsize(8)
    ax.set_title('各仓库入库量占比', fontsize=14, fontweight='bold')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'warehouse_distribution.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")
    return wh_total


# ---- HTML 报告 ----
def generate_html_report():
    import base64

    def img_to_b64(path):
        with open(path, 'rb') as f:
            return base64.b64encode(f.read()).decode()

    charts = {
        'monthly_trend': img_to_b64(os.path.join(OUTPUT_DIR, 'monthly_trend.png')),
        'production_line': img_to_b64(os.path.join(OUTPUT_DIR, 'production_line.png')),
        'top_lines_monthly': img_to_b64(os.path.join(OUTPUT_DIR, 'top_lines_monthly.png')),
        'material_analysis': img_to_b64(os.path.join(OUTPUT_DIR, 'material_analysis.png')),
        'warehouse_distribution': img_to_b64(os.path.join(OUTPUT_DIR, 'warehouse_distribution.png')),
    }

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>生产入库产能多维度分析报告</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: 'Microsoft YaHei', 'SimHei', sans-serif; background: #f0f2f5; color: #333; }}
.container {{ max-width: 1200px; margin: 0 auto; padding: 20px; }}
.header {{ background: linear-gradient(135deg, #1a73e8, #0d47a1); color: white; padding: 30px 40px; border-radius: 12px; margin-bottom: 30px; }}
.header h1 {{ font-size: 28px; margin-bottom: 8px; }}
.header p {{ font-size: 14px; opacity: 0.85; }}
.card {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); }}
.card h2 {{ font-size: 20px; color: #1a73e8; margin-bottom: 16px; border-bottom: 2px solid #e8f0fe; padding-bottom: 10px; }}
.card img {{ width: 100%; border-radius: 8px; }}
.footer {{ text-align: center; color: #999; padding: 20px; font-size: 12px; }}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>📊 生产入库产能多维度分析报告</h1>
<p>数据范围: 2025-01-02 ~ 2026-07-07 | 共 55,149 条记录 | 17 条产线</p>
</div>

<div class="card">
<h2>一、月度入库趋势</h2>
<img src="data:image/png;base64,{charts['monthly_trend']}" alt="月度趋势">
</div>

<div class="card">
<h2>二、产线产能分析</h2>
<img src="data:image/png;base64,{charts['production_line']}" alt="产线产能">
</div>

<div class="card">
<h2>三、Top 8 产线月度趋势</h2>
<img src="data:image/png;base64,{charts['top_lines_monthly']}" alt="Top产线月度趋势">
</div>

<div class="card">
<h2>四、物料品类分析</h2>
<img src="data:image/png;base64,{charts['material_analysis']}" alt="物料品类">
</div>

<div class="card">
<h2>五、仓库分布</h2>
<img src="data:image/png;base64,{charts['warehouse_distribution']}" alt="仓库分布">
</div>

<div class="footer">
<p>报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 数据来源: KD_生产入库单_2025V2.0</p>
</div>
</div>
</body>
</html>"""

    report_path = r"d:\datatest\analysis\生产入库产能分析报告.html"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  Report saved: {report_path}")
    return report_path


# ---- Main ----
def main():
    print("=" * 60)
    print("  生产入库产能多维度分析")
    print("=" * 60)

    print("\n[1/5] 加载数据...")
    df = load_data()
    print(f"  加载完成: {len(df)} 条记录, {df['生产车间'].nunique()} 条产线")

    print("\n[2/5] 月度趋势分析...")
    monthly_trend(df)

    print("\n[3/5] 产线产能分析...")
    production_line_analysis(df)

    print("\n[4/5] 物料品类 + 仓库分析...")
    material_analysis(df)
    warehouse_analysis(df)

    print("\n[5/5] 生成 HTML 报告...")
    report_path = generate_html_report()

    print("\n" + "=" * 60)
    print(f"  ✅ 分析完成！")
    print(f"  报告: {report_path}")
    print(f"  图表: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == '__main__':
    main()
