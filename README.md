# mx-data-analysis

生产入库产能多维度分析工具

## 项目简介

基于生产入库单数据（KD_生产入库单），对生产产能进行多维度统计分析，自动生成可视化分析图表和 HTML 报告。

## 分析维度

### production_analysis.py (V1)
- 月度入库趋势（应收 vs 实收）
- 完成率分析
- 产线分布
- 物料分析
- 仓库分布

### production_analysis_v2.py (V2 增强版)
- 所有 V1 维度 +
- 季度趋势分析
- 宽幅 / 长度分析
- 宽幅-长度热力图
- 产线-物料热力图
- 仓库-产线流量分析
- 效率分析
- 异常检测
- KPI 仪表盘
- 生成增强版 HTML 报告

## 技术栈

- Python 3
- pandas — 数据处理
- matplotlib + seaborn — 可视化
- numpy — 数值计算

## 数据源

需要 `KD_生产入库单_2025V2.0.xlsx` 文件（不入库，请自行准备）。

## 使用方法

```bash
# 安装依赖
pip install pandas matplotlib seaborn numpy openpyxl

# 运行 V1 分析
python production_analysis.py

# 运行 V2 增强版分析
python production_analysis_v2.py
```

输出保存在 `analysis/charts/`（V1）或 `analysis/charts_v2/`（V2）目录下。
