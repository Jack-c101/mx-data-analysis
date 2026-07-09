"""生产入库产能多维度分析 — 增强版 V2"""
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
OUTPUT_DIR = r"d:\datatest\analysis\charts_v2"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# 中文字体
import matplotlib.font_manager as fm
sns.set_style("whitegrid")
fm._load_fontmanager(try_read_cache=False)
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'SimSun', 'STKaiti', 'STSong', 'Arial Unicode MS', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False


# ============================================================
# 数据加载
# ============================================================
def load_data():
    df = pd.read_excel(DATA_PATH)
    df['日期'] = pd.to_datetime(df['日期'])
    df['生产日期'] = pd.to_datetime(df['生产日期'], errors='coerce')
    df['年'] = df['日期'].dt.year
    df['月'] = df['日期'].dt.month
    df['年月'] = df['日期'].dt.to_period('M')
    df['季度'] = df['日期'].dt.to_period('Q')
    df['应收数量'] = pd.to_numeric(df['应收数量'], errors='coerce')
    df['实收数量'] = pd.to_numeric(df['实收数量'], errors='coerce')
    df['宽幅'] = pd.to_numeric(df['辅助属性.宽幅（mm）'], errors='coerce')
    df['长度'] = pd.to_numeric(df['辅助属性.长度（m）'], errors='coerce')
    df['完成率'] = (df['实收数量'] / df['应收数量'] * 100).clip(0, 200)
    return df


# ============================================================
# 原有分析维度
# ============================================================
def monthly_trend(df):
    monthly = df.groupby('年月').agg(
        应收数量=('应收数量', 'sum'),
        实收数量=('实收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index()
    monthly['年月_str'] = monthly['年月'].astype(str)
    monthly['完成率'] = (monthly['实收数量'] / monthly['应收数量'] * 100).round(1)

    fig, axes = plt.subplots(2, 1, figsize=(16, 10))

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
    ax1.set_title('月度生产入库趋势', fontsize=15, fontweight='bold')
    ax1.legend(loc='upper left', fontsize=10)
    ax1.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'{x:,.0f}'))
    for bar in bars2:
        h = bar.get_height()
        if h > 0:
            ax1.text(bar.get_x() + bar.get_width()/2, h + 5, f'{h:,.0f}',
                    ha='center', va='bottom', fontsize=7)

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


def production_line_analysis(df):
    line_total = df.groupby('生产车间').agg(
        实收数量=('实收数量', 'sum'),
        应收数量=('应收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index()
    line_total['完成率'] = (line_total['实收数量'] / line_total['应收数量'] * 100).round(1)
    line_total = line_total.sort_values('实收数量', ascending=True)

    fig, axes = plt.subplots(1, 2, figsize=(18, 10))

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

    colors_cat = plt.cm.Set3(np.linspace(0, 1, len(top10_with_other)))
    wedges, texts, autotexts = axes[0].pie(
        top10_with_other['实收数量'], labels=top10_with_other['物料名称'],
        autopct='%1.1f%%', colors=colors_cat, startangle=140,
        textprops={'fontsize': 9}
    )
    axes[0].set_title('物料品类入库占比', fontsize=14, fontweight='bold')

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


# ============================================================
# 新增: 维度8 — KPI 仪表盘
# ============================================================
def kpi_dashboard(df):
    """维度8: KPI 仪表盘"""
    total_actual = df['实收数量'].sum()
    total_plan = df['应收数量'].sum()
    avg_completion = (total_actual / total_plan * 100) if total_plan else 0
    date_range_days = (df['日期'].max() - df['日期'].min()).days
    daily_avg = total_actual / max(date_range_days, 1)
    monthly_avg = total_actual / df['年月'].nunique()

    top_lines = df.groupby('生产车间')['实收数量'].sum().nlargest(5)
    top_materials = df.groupby('物料名称')['实收数量'].sum().nlargest(5)
    top_warehouses = df.groupby('仓库')['实收数量'].sum().nlargest(5)

    stats = {
        'total_actual': total_actual,
        'total_plan': total_plan,
        'avg_completion': avg_completion,
        'record_count': len(df),
        'line_count': df['生产车间'].nunique(),
        'material_count': df['物料名称'].nunique(),
        'warehouse_count': df['仓库'].nunique(),
        'date_start': df['日期'].min().strftime('%Y-%m-%d'),
        'date_end': df['日期'].max().strftime('%Y-%m-%d'),
        'monthly_avg': monthly_avg,
        'daily_avg': daily_avg,
        'top_lines': top_lines,
        'top_materials': top_materials,
        'top_warehouses': top_warehouses,
    }

    fig, axes = plt.subplots(1, 4, figsize=(18, 4))
    metrics = [
        ('总入库量', f'{total_actual/1e4:,.0f}万㎡', '#1a73e8'),
        ('月均入库', f'{monthly_avg/1e4:,.0f}万㎡', '#0d904f'),
        ('平均完成率', f'{avg_completion:.1f}%', '#e8710a'),
        ('产线数/物料数', f'{stats["line_count"]}条 / {stats["material_count"]}种', '#9334e6'),
    ]
    for ax, (title, value, color) in zip(axes, metrics):
        ax.text(0.5, 0.65, value, ha='center', va='center', fontsize=26, fontweight='bold', color=color)
        ax.text(0.5, 0.25, title, ha='center', va='center', fontsize=13, color='#666')
        ax.set_xlim(0, 1); ax.set_ylim(0, 1)
        ax.axis('off')

    fig.suptitle('生产入库产能 KPI 仪表盘', fontsize=16, fontweight='bold', y=1.02)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'kpi_dashboard.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")
    return stats


# ============================================================
# 新增: 维度1 — 宽幅规格分析
# ============================================================
def width_analysis(df):
    """维度1: 宽幅规格分析"""
    bins = [0, 500, 1000, 1500, 2000, float('inf')]
    labels = ['<500mm', '500-1000mm', '1000-1500mm', '1500-2000mm', '≥2000mm']
    df['宽幅档'] = pd.cut(df['宽幅'], bins=bins, labels=labels)

    width_stats = df.groupby('宽幅档', observed=False).agg(
        实收数量=('实收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    axes[0].pie(width_stats['实收数量'], labels=width_stats['宽幅档'],
                autopct='%1.1f%%', colors=plt.cm.Set2(np.linspace(0, 1, len(width_stats))),
                textprops={'fontsize': 10})
    axes[0].set_title('各宽幅档位入库占比', fontsize=14, fontweight='bold')

    bars = axes[1].bar(width_stats['宽幅档'], width_stats['实收数量'] / 1e4,
                       color=plt.cm.Blues(np.linspace(0.4, 0.9, len(width_stats))))
    axes[1].set_ylabel('实收数量 (万 ㎡)', fontsize=11)
    axes[1].set_title('各宽幅档位入库量', fontsize=14, fontweight='bold')
    axes[1].tick_params(axis='x', rotation=30)
    for bar, v in zip(bars, width_stats['实收数量'] / 1e4):
        axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                    f'{v:,.0f}万', ha='center', fontsize=9)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'width_analysis.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")

    # 宽幅-月度趋势堆叠面积图
    width_monthly = df.groupby(['年月', '宽幅档'], observed=False)['实收数量'].sum().unstack(fill_value=0)

    fig2, ax = plt.subplots(figsize=(14, 6))
    ax.stackplot(range(len(width_monthly)), *[width_monthly[c] / 1e4 for c in width_monthly.columns],
                 labels=width_monthly.columns, alpha=0.8,
                 colors=plt.cm.Set2(np.linspace(0, 1, len(width_monthly.columns))))
    ax.set_xticks(range(len(width_monthly)))
    ax.set_xticklabels([str(x) for x in width_monthly.index], rotation=45, ha='right', fontsize=8)
    ax.set_ylabel('实收数量 (万 ㎡)', fontsize=11)
    ax.set_title('各宽幅档位月度趋势', fontsize=14, fontweight='bold')
    ax.legend(loc='upper left', fontsize=9)
    plt.tight_layout()
    path2 = os.path.join(OUTPUT_DIR, 'width_monthly_trend.png')
    fig2.savefig(path2, dpi=150, bbox_inches='tight')
    plt.close(fig2)
    print(f"  Saved: {path2}")

    return width_stats


# ============================================================
# 新增: 维度2 — 长米数分析 + 宽幅×长度热力图
# ============================================================
def length_analysis(df):
    """维度2: 长米数分析 + 宽幅-长度热力图"""
    bins = [0, 500, 1000, 2000, 5000, float('inf')]
    labels = ['<500m', '500-1000m', '1000-2000m', '2000-5000m', '≥5000m']
    df['长度档'] = pd.cut(df['长度'], bins=bins, labels=labels)

    length_stats = df.groupby('长度档', observed=False).agg(
        实收数量=('实收数量', 'sum'),
        单据数=('单据编号', 'nunique')
    ).reset_index()

    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    axes[0].pie(length_stats['实收数量'], labels=length_stats['长度档'],
                autopct='%1.1f%%', colors=plt.cm.Pastel1(np.linspace(0, 1, len(length_stats))),
                textprops={'fontsize': 10})
    axes[0].set_title('各长度档位入库占比', fontsize=14, fontweight='bold')

    bars = axes[1].bar(length_stats['长度档'], length_stats['实收数量'] / 1e4,
                       color=plt.cm.Greens(np.linspace(0.4, 0.9, len(length_stats))))
    axes[1].set_ylabel('实收数量 (万 ㎡)', fontsize=11)
    axes[1].set_title('各长度档位入库量', fontsize=14, fontweight='bold')
    axes[1].tick_params(axis='x', rotation=30)
    for bar, v in zip(bars, length_stats['实收数量'] / 1e4):
        axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 5,
                    f'{v:,.0f}万', ha='center', fontsize=9)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'length_analysis.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")

    # 宽幅-长度热力图
    if '宽幅档' not in df.columns:
        w_bins = [0, 500, 1000, 1500, 2000, float('inf')]
        w_labels = ['<500mm', '500-1000mm', '1000-1500mm', '1500-2000mm', '≥2000mm']
        df['宽幅档'] = pd.cut(df['宽幅'], bins=w_bins, labels=w_labels)

    cross = df.groupby(['宽幅档', '长度档'], observed=False)['实收数量'].sum().unstack(fill_value=0)

    fig2, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(cross / 1e4, annot=True, fmt='.0f', cmap='YlOrRd',
                ax=ax, cbar_kws={'label': '万 ㎡'}, linewidths=0.5)
    ax.set_title('宽幅 × 长度 入库量热力图 (万㎡)', fontsize=14, fontweight='bold')
    ax.set_xlabel('长度档位', fontsize=11)
    ax.set_ylabel('宽幅档位', fontsize=11)
    plt.tight_layout()
    path2 = os.path.join(OUTPUT_DIR, 'width_length_heatmap.png')
    fig2.savefig(path2, dpi=150, bbox_inches='tight')
    plt.close(fig2)
    print(f"  Saved: {path2}")

    return length_stats, cross


# ============================================================
# 新增: 维度3 — 季度趋势
# ============================================================
def quarterly_trend(df):
    """维度3: 季度趋势分析"""
    quarterly = df.groupby('季度').agg(
        实收数量=('实收数量', 'sum'),
        应收数量=('应收数量', 'sum'),
        单据数=('单据编号', 'nunique'),
        产线数=('生产车间', 'nunique')
    ).reset_index()
    quarterly['季度_str'] = quarterly['季度'].astype(str)
    quarterly['完成率'] = (quarterly['实收数量'] / quarterly['应收数量'] * 100).round(1)
    quarterly['环比增长'] = quarterly['实收数量'].pct_change() * 100

    fig, axes = plt.subplots(2, 1, figsize=(14, 10))

    ax1 = axes[0]
    x = range(len(quarterly))
    w = 0.35
    ax1.bar([i-w/2 for i in x], quarterly['应收数量']/1e4, w, label='应收(万)', color='#7EB9DE', alpha=0.85)
    ax1.bar([i+w/2 for i in x], quarterly['实收数量']/1e4, w, label='实收(万)', color='#E8734A', alpha=0.85)
    ax1.set_xticks(x)
    ax1.set_xticklabels(quarterly['季度_str'], fontsize=10)
    ax1.set_ylabel('数量 (万 ㎡)', fontsize=11)
    ax1.set_title('季度生产入库趋势', fontsize=14, fontweight='bold')
    ax1.legend()

    ax2 = axes[1]
    valid = quarterly['环比增长'].notna()
    colors_bar = ['#2E86AB' if v > 0 else '#E8734A' for v in quarterly.loc[valid, '环比增长']]
    ax2.bar(quarterly.loc[valid, '季度_str'], quarterly.loc[valid, '环比增长'], color=colors_bar)
    ax2.axhline(y=0, color='black', linewidth=0.5)
    ax2.set_ylabel('环比增长率 (%)', fontsize=11)
    ax2.set_title('季度环比增长率', fontsize=14, fontweight='bold')
    for i, (idx, row) in enumerate(quarterly[valid].iterrows()):
        ax2.text(i, row['环比增长'] + (2 if row['环比增长'] > 0 else -5),
                f'{row["环比增长"]:.1f}%', ha='center', fontsize=10)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'quarterly_trend.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")
    return quarterly


# ============================================================
# 新增: 维度4 — 产线×物料交叉热力图
# ============================================================
def line_material_heatmap(df):
    """维度4: 产线-物料交叉热力图"""
    top_mats = df.groupby('物料名称')['实收数量'].sum().nlargest(10).index.tolist()
    top_lines = df.groupby('生产车间')['实收数量'].sum().nlargest(12).index.tolist()

    df_filtered = df[df['物料名称'].isin(top_mats) & df['生产车间'].isin(top_lines)]
    cross = df_filtered.groupby(['生产车间', '物料名称'])['实收数量'].sum().unstack(fill_value=0)
    cross = cross.reindex(index=top_lines, columns=top_mats, fill_value=0)

    fig, ax = plt.subplots(figsize=(16, 10))
    sns.heatmap(cross / 1e4, annot=True, fmt='.0f', cmap='YlOrRd',
                ax=ax, cbar_kws={'label': '万 ㎡'}, linewidths=0.5,
                annot_kws={'fontsize': 7})
    ax.set_title('产线 × 物料 Top10 入库量热力图 (万㎡)', fontsize=14, fontweight='bold')
    ax.set_xlabel('物料名称', fontsize=11)
    ax.set_ylabel('生产车间', fontsize=11)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.yticks(fontsize=9)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'line_material_heatmap.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")
    return cross


# ============================================================
# 新增: 维度5 — 生产效率分析
# ============================================================
def efficiency_analysis(df):
    """维度5: 生产效率分析"""
    fig, axes = plt.subplots(1, 2, figsize=(16, 6))

    # 完成率直方图
    valid = df[(df['完成率'] > 0) & (df['完成率'] < 200)]
    axes[0].hist(valid['完成率'], bins=50, color='#2E86AB', alpha=0.8, edgecolor='white')
    axes[0].axvline(x=100, color='red', linestyle='--', linewidth=1.5, label='100%')
    axes[0].axvline(x=valid['完成率'].median(), color='orange', linestyle='--', linewidth=1.5,
                    label=f'中位数 {valid["完成率"].median():.1f}%')
    axes[0].set_xlabel('完成率 (%)', fontsize=11)
    axes[0].set_ylabel('单据数', fontsize=11)
    axes[0].set_title('入库完成率分布', fontsize=14, fontweight='bold')
    axes[0].legend()

    # 各产线完成率箱线图
    line_order = df.groupby('生产车间')['完成率'].median().sort_values().index.tolist()
    bp_data = [df[df['生产车间'] == l]['完成率'].dropna().clip(0, 200).values for l in line_order]
    bp = axes[1].boxplot(bp_data, vert=False, patch_artist=True,
                         medianprops={'color': 'red', 'linewidth': 1.5})
    for patch in bp['boxes']:
        patch.set_facecolor('#7EB9DE')
        patch.set_alpha(0.7)
    axes[1].set_yticklabels(line_order, fontsize=8)
    axes[1].axvline(x=100, color='green', linestyle='--', linewidth=1, alpha=0.7)
    axes[1].set_xlabel('完成率 (%)', fontsize=11)
    axes[1].set_title('各产线完成率分布', fontsize=14, fontweight='bold')

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'efficiency_analysis.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")

    line_efficiency = df.groupby('生产车间').agg(
        平均完成率=('完成率', 'mean'),
        中位完成率=('完成率', 'median'),
        单据数=('单据编号', 'nunique')
    ).round(1).sort_values('中位完成率', ascending=False)

    return line_efficiency


# ============================================================
# 新增: 维度6 — 仓库×产线流向
# ============================================================
def warehouse_line_flow(df):
    """维度6: 仓库-产线流向分析"""
    top_wh = df.groupby('仓库')['实收数量'].sum().nlargest(10).index.tolist()
    top_lines = df.groupby('生产车间')['实收数量'].sum().nlargest(10).index.tolist()

    df_filtered = df[df['仓库'].isin(top_wh) & df['生产车间'].isin(top_lines)]
    cross = df_filtered.groupby(['仓库', '生产车间'])['实收数量'].sum().unstack(fill_value=0)
    cross = cross.reindex(index=top_wh, columns=top_lines, fill_value=0)

    fig, ax = plt.subplots(figsize=(14, 10))
    sns.heatmap(cross / 1e4, annot=True, fmt='.0f', cmap='Blues',
                ax=ax, cbar_kws={'label': '万 ㎡'}, linewidths=0.5,
                annot_kws={'fontsize': 8})
    ax.set_title('仓库 × 产线 入库流向热力图 (万㎡)', fontsize=14, fontweight='bold')
    ax.set_xlabel('生产车间', fontsize=11)
    ax.set_ylabel('仓库', fontsize=11)
    plt.xticks(rotation=45, ha='right', fontsize=8)
    plt.yticks(fontsize=9)
    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'warehouse_line_flow.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")
    return cross


# ============================================================
# 新增: 维度7 — 异常检测
# ============================================================
def outlier_detection(df):
    """维度7: 异常单据检测 (基于 IQR)"""
    Q1 = df['实收数量'].quantile(0.25)
    Q3 = df['实收数量'].quantile(0.75)
    IQR = Q3 - Q1
    lower = Q1 - 1.5 * IQR
    upper = Q3 + 1.5 * IQR

    outliers = df[(df['实收数量'] < lower) | (df['实收数量'] > upper)].copy()
    outliers['异常类型'] = np.where(outliers['实收数量'] < lower, '偏低', '偏高')

    print(f"  异常单据: {len(outliers)} 条 ({len(outliers)/len(df)*100:.1f}%)")
    print(f"  IQR 范围: [{lower:.0f}, {upper:.0f}], 偏低: {(outliers['异常类型']=='偏低').sum()}, 偏高: {(outliers['异常类型']=='偏高').sum()}")

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    line_out = outliers.groupby('生产车间').size().sort_values(ascending=False)
    line_out.head(10).plot(kind='barh', ax=axes[0], color='#E8734A')
    axes[0].set_title('异常单据 Top 10 产线', fontsize=13, fontweight='bold')
    axes[0].set_xlabel('异常单据数')

    mat_out = outliers.groupby('物料名称').size().sort_values(ascending=False)
    mat_out.head(10).plot(kind='barh', ax=axes[1], color='#7EB9DE')
    axes[1].set_title('异常单据 Top 10 物料', fontsize=13, fontweight='bold')
    axes[1].set_xlabel('异常单据数')

    monthly_out = outliers.groupby('年月').size()
    monthly_out.plot(kind='bar', ax=axes[2], color='#9334e6', alpha=0.7)
    axes[2].set_title('异常单据月度分布', fontsize=13, fontweight='bold')
    axes[2].set_xlabel('年月')
    axes[2].set_ylabel('异常单据数')
    axes[2].tick_params(axis='x', rotation=45, labelsize=7)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, 'outlier_detection.png')
    fig.savefig(path, dpi=150, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved: {path}")

    return outliers


# ============================================================
# 增强版 HTML 报告生成
# ============================================================
def generate_enhanced_html(stats, chart_files):
    """生成增强版 HTML 报告"""
    import base64

    def img_to_b64(path):
        with open(path, 'rb') as f:
            return base64.b64encode(f.read()).decode()

    b64_charts = {}
    for key, fpath in chart_files.items():
        if os.path.exists(fpath):
            b64_charts[key] = img_to_b64(fpath)
            print(f"  Embedded: {os.path.basename(fpath)}")
        else:
            print(f"  WARNING: Missing chart: {fpath}")

    def top_table(items, unit='万㎡'):
        rows = ''
        for i, (name, val) in enumerate(items.items()):
            rows += f'<tr><td>{i+1}</td><td>{name}</td><td>{val/1e4:,.0f} {unit}</td></tr>'
        return rows

    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>生产入库产能多维度分析报告（增强版）</title>
<style>
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
body {{ font-family: 'Microsoft YaHei', 'SimHei', sans-serif; background: #f0f2f5; color: #333; }}
.container {{ max-width: 1300px; margin: 0 auto; padding: 20px; }}
.header {{ background: linear-gradient(135deg, #1a73e8, #0d47a1); color: white; padding: 30px 40px; border-radius: 12px; margin-bottom: 30px; }}
.header h1 {{ font-size: 28px; margin-bottom: 8px; }}
.header p {{ font-size: 14px; opacity: 0.85; }}
.header-stats {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin-top: 16px; }}
.header-stat {{ text-align: center; }}
.header-stat .num {{ font-size: 22px; font-weight: bold; }}
.header-stat .lbl {{ font-size: 12px; opacity: 0.8; }}
.card {{ background: white; border-radius: 12px; padding: 24px; margin-bottom: 24px; box-shadow: 0 2px 12px rgba(0,0,0,0.06); }}
.card h2 {{ font-size: 20px; color: #1a73e8; margin-bottom: 16px; border-bottom: 2px solid #e8f0fe; padding-bottom: 10px; }}
.card img {{ width: 100%; border-radius: 8px; }}
.card table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
.card table th {{ background: #f5f7fa; padding: 8px 12px; text-align: left; border-bottom: 2px solid #ddd; }}
.card table td {{ padding: 6px 12px; border-bottom: 1px solid #eee; }}
.two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
.footer {{ text-align: center; color: #999; padding: 20px; font-size: 12px; }}
</style>
</head>
<body>
<div class="container">
<div class="header">
<h1>📊 生产入库产能多维度分析报告（增强版）</h1>
<p>数据范围: {stats['date_start']} ~ {stats['date_end']} | 共 {stats['record_count']:,} 条记录 | {stats['line_count']} 条产线 | {stats['warehouse_count']} 个仓库</p>
<div class="header-stats">
<div class="header-stat"><div class="num">{stats['total_actual']/1e4:,.0f}万㎡</div><div class="lbl">总入库量</div></div>
<div class="header-stat"><div class="num">{stats['monthly_avg']/1e4:,.0f}万㎡</div><div class="lbl">月均入库</div></div>
<div class="header-stat"><div class="num">{stats['avg_completion']:.1f}%</div><div class="lbl">平均完成率</div></div>
<div class="header-stat"><div class="num">{stats['material_count']}种</div><div class="lbl">物料品类</div></div>
</div>
</div>

<div class="card">
<h2>一、KPI 仪表盘</h2>
<div class="two-col">
<div><img src="data:image/png;base64,{b64_charts.get('kpi_dashboard', '')}" alt="KPI仪表盘"></div>
<div>
<h3 style="margin-bottom:10px;color:#1a73e8;">Top 5 产线</h3>
<table><tr><th>#</th><th>产线</th><th>入库量</th></tr>{top_table(stats['top_lines'])}</table>
<h3 style="margin:16px 0 10px;color:#1a73e8;">Top 5 物料</h3>
<table><tr><th>#</th><th>物料</th><th>入库量</th></tr>{top_table(stats['top_materials'])}</table>
<h3 style="margin:16px 0 10px;color:#1a73e8;">Top 5 仓库</h3>
<table><tr><th>#</th><th>仓库</th><th>入库量</th></tr>{top_table(stats['top_warehouses'])}</table>
</div>
</div>
</div>

<div class="card"><h2>二、月度入库趋势</h2>
<img src="data:image/png;base64,{b64_charts.get('monthly_trend', '')}" alt="月度趋势"></div>

<div class="card"><h2>三、季度趋势分析</h2>
<img src="data:image/png;base64,{b64_charts.get('quarterly_trend', '')}" alt="季度趋势"></div>

<div class="card"><h2>四、产线产能分析</h2>
<img src="data:image/png;base64,{b64_charts.get('production_line', '')}" alt="产线产能"></div>

<div class="card"><h2>五、Top 8 产线月度趋势</h2>
<img src="data:image/png;base64,{b64_charts.get('top_lines_monthly', '')}" alt="Top产线"></div>

<div class="card"><h2>六、物料品类分析</h2>
<img src="data:image/png;base64,{b64_charts.get('material_analysis', '')}" alt="物料"></div>

<div class="card"><h2>七、仓库分布</h2>
<img src="data:image/png;base64,{b64_charts.get('warehouse_distribution', '')}" alt="仓库"></div>

<div class="card"><h2>八、宽幅规格分析</h2>
<img src="data:image/png;base64,{b64_charts.get('width_analysis', '')}" alt="宽幅"></div>

<div class="card"><h2>九、宽幅月度趋势</h2>
<img src="data:image/png;base64,{b64_charts.get('width_monthly_trend', '')}" alt="宽幅月度"></div>

<div class="card"><h2>十、长米数分析</h2>
<img src="data:image/png;base64,{b64_charts.get('length_analysis', '')}" alt="长度"></div>

<div class="card"><h2>十一、宽幅×长度热力图</h2>
<img src="data:image/png;base64,{b64_charts.get('width_length_heatmap', '')}" alt="宽幅长度热力图"></div>

<div class="card"><h2>十二、产线×物料交叉分析</h2>
<img src="data:image/png;base64,{b64_charts.get('line_material_heatmap', '')}" alt="产线物料"></div>

<div class="card"><h2>十三、仓库×产线流向分析</h2>
<img src="data:image/png;base64,{b64_charts.get('warehouse_line_flow', '')}" alt="流向"></div>

<div class="card"><h2>十四、生产效率分析</h2>
<img src="data:image/png;base64,{b64_charts.get('efficiency_analysis', '')}" alt="效率"></div>

<div class="card"><h2>十五、异常单据检测</h2>
<img src="data:image/png;base64,{b64_charts.get('outlier_detection', '')}" alt="异常检测"></div>

<div class="footer">
<p>报告生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 数据来源: KD_生产入库单_2025V2.0 | 分析工具: Python + Matplotlib + Seaborn</p>
</div>
</div>
</body>
</html>"""

    report_path = r"d:\datatest\analysis\生产入库产能分析报告_增强版.html"
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"  Report saved: {report_path}")
    return report_path


# ============================================================
# Main
# ============================================================
def main():
    print("=" * 60)
    print("  生产入库产能多维度分析（增强版 V2）")
    print("=" * 60)

    print("\n[1/9] 加载数据...")
    df = load_data()
    print(f"  加载完成: {len(df)} 条记录, {df['生产车间'].nunique()} 条产线")

    print("\n[2/9] KPI 仪表盘...")
    stats = kpi_dashboard(df)

    print("\n[3/9] 原有5维度分析...")
    monthly_trend(df)
    production_line_analysis(df)
    material_analysis(df)
    warehouse_analysis(df)

    print("\n[4/9] 宽幅规格分析...")
    width_analysis(df)

    print("\n[5/9] 长米数分析 + 热力图...")
    length_analysis(df)

    print("\n[6/9] 季度趋势分析...")
    quarterly_trend(df)

    print("\n[7/9] 产线×物料交叉 + 仓库×产线流向...")
    line_material_heatmap(df)
    warehouse_line_flow(df)

    print("\n[8/9] 生产效率 + 异常检测...")
    efficiency_analysis(df)
    outlier_detection(df)

    print("\n[9/9] 生成增强版 HTML 报告...")
    chart_files = {
        'kpi_dashboard': os.path.join(OUTPUT_DIR, 'kpi_dashboard.png'),
        'monthly_trend': os.path.join(OUTPUT_DIR, 'monthly_trend.png'),
        'production_line': os.path.join(OUTPUT_DIR, 'production_line.png'),
        'top_lines_monthly': os.path.join(OUTPUT_DIR, 'top_lines_monthly.png'),
        'material_analysis': os.path.join(OUTPUT_DIR, 'material_analysis.png'),
        'warehouse_distribution': os.path.join(OUTPUT_DIR, 'warehouse_distribution.png'),
        'width_analysis': os.path.join(OUTPUT_DIR, 'width_analysis.png'),
        'width_monthly_trend': os.path.join(OUTPUT_DIR, 'width_monthly_trend.png'),
        'length_analysis': os.path.join(OUTPUT_DIR, 'length_analysis.png'),
        'width_length_heatmap': os.path.join(OUTPUT_DIR, 'width_length_heatmap.png'),
        'line_material_heatmap': os.path.join(OUTPUT_DIR, 'line_material_heatmap.png'),
        'warehouse_line_flow': os.path.join(OUTPUT_DIR, 'warehouse_line_flow.png'),
        'efficiency_analysis': os.path.join(OUTPUT_DIR, 'efficiency_analysis.png'),
        'outlier_detection': os.path.join(OUTPUT_DIR, 'outlier_detection.png'),
        'quarterly_trend': os.path.join(OUTPUT_DIR, 'quarterly_trend.png'),
    }
    report_path = generate_enhanced_html(stats, chart_files)

    print("\n" + "=" * 60)
    print(f"  ✅ 增强版分析完成！")
    print(f"  报告: {report_path}")
    print(f"  图表: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == '__main__':
    main()
