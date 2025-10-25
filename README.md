# 📊 KronosViz

基于 Plotly 和 Gradio 的交互式金融数据可视化工具，支持预测值与实际值的对比分析。

## ✨ 功能特性

- 🎨 **交互式图表** - 使用 Plotly 生成高度交互的图表
- 🌐 **Web UI** - 基于 Gradio 的现代化 Web 界面
- 📈 **多种图表类型** - 价格对比、K线图、散点图、准确度分析
- 📁 **数据上传** - 支持 CSV 数据文件上传和处理
- 🚀 **一键生成** - 快速生成所有图表类型
- 🔗 **公共链接分享** - 支持 `--share` 选项创建可分享的公共链接
- ⚙️ **灵活配置** - 支持自定义端口和启动选项

## 🚀 快速开始

### 安装依赖
```bash
uv sync
```

### 启动 Web UI（推荐）
```bash
# 本地访问
uv run python web-ui.py

# 启用公共链接分享
uv run python web-ui.py --share

# 指定端口号
uv run python web-ui.py --port 8080

# 同时启用分享和指定端口
uv run python web-ui.py --share --port 8080
```
访问：http://localhost:7860（或指定端口）

### 命令行生成图表
```bash
uv run python src/chart_generator.py data/your_data.csv
```

## 🎛️ 命令行选项

### Web UI 启动选项

| 选项 | 描述 | 示例 |
|------|------|------|
| `--share` | 启用公共链接分享 | `python web-ui.py --share` |
| `--port PORT` | 指定端口号 | `python web-ui.py --port 8080` |
| `--help` | 显示帮助信息 | `python web-ui.py --help` |

### 使用示例
```bash
# 查看所有可用选项
python web-ui.py --help

# 本地启动（默认端口 7860）
python web-ui.py

# 启用公共链接分享
python web-ui.py --share

# 自定义端口
python web-ui.py --port 8080

# 组合使用
python web-ui.py --share --port 8080
```

## 📊 生成的图表

在 `outputs/` 目录中会生成4个交互式HTML图表：

1. **`kronos_price_comparison.html`** - 价格对比图（实际 vs 预测）
2. **`kronos_candlestick.html`** - K线图（OHLC数据）
3. **`kronos_prediction_accuracy.html`** - 预测准确度分析
4. **`kronos_scatter_comparison.html`** - 散点图对比分析

## 📁 项目结构

```
KronosViz/
├── src/
│   ├── charts/              # 图表生成模块
│   │   ├── types.py         # 类型定义
│   │   ├── data_loader.py   # 数据加载
│   │   ├── plot_creator.py # 图表创建
│   │   └── generator.py     # 主生成器
│   ├── web/                # Web UI模块
│   │   └── app.py          # Gradio应用
│   └── chart_generator.py  # 命令行工具
├── data/                   # 数据文件
├── outputs/               # 生成的图表
├── config/                # 配置文件
│   └── prediction_config.yaml
├── web-ui.py             # Web UI启动脚本
└── pyproject.toml        # UV项目配置
```

## 🛠️ 开发

### 添加依赖
```bash
uv add package-name
```

### 更新依赖
```bash
uv sync --upgrade
```

## 📝 数据格式

CSV文件应包含以下列：
- `timestamp` - 时间戳
- `open`, `high`, `low`, `close` - OHLC价格数据
- `volume` - 成交量
- `predicted_open`, `predicted_high`, `predicted_low`, `predicted_close` - 预测值（可选）
- `predicted_volume` - 预测成交量（可选）

## 🎯 使用场景

- 金融数据分析
- 预测模型评估
- 交易策略回测
- 数据可视化展示

## 📄 许可证

MIT License