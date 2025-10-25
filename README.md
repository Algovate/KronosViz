# 📊 KronosViz

基于 Plotly 和 Gradio 的交互式金融数据可视化工具，支持预测值与实际值的对比分析。

## ✨ 功能特性

- 🔮 **智能预测** - 基于 Kronos 模型的金融时间序列预测
- 🎨 **交互式图表** - 使用 Plotly 生成高度交互的图表
- 🌐 **Web UI** - 基于 Gradio 的现代化 Web 界面
- 📈 **多种图表类型** - 价格对比、K线图、散点图、准确度分析
- 📁 **数据上传** - 支持 CSV 数据文件上传和处理
- 🚀 **一键生成** - 快速生成所有图表类型
- 🔗 **公共链接分享** - 支持 `--share` 选项创建可分享的公共链接
- ⚙️ **灵活配置** - 支持自定义端口和启动选项
- 📊 **智能文件命名** - 自动生成包含配置信息的文件名

## 🚀 快速开始

### 安装依赖
```bash
uv sync
```

### 运行预测管道
```bash
# 生成预测数据（推荐第一步）
uv run python src/prediction_pipeline.py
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

### 生成图表（可选）
```bash
# 从预测数据生成图表（推荐）
uv run python src/chart_generator.py outputs/NeoQuasar-Kronos-base_btc_lb400_pred120_20251025_210803.csv

# 从原始数据生成图表
uv run python src/chart_generator.py data/your_data.csv
```

## 🎛️ 命令行选项

### 预测管道选项

预测管道使用配置文件 `config/prediction_config.yaml` 进行配置，无需命令行参数。

### Web UI 启动选项

| 选项 | 描述 | 示例 |
|------|------|------|
| `--share` | 启用公共链接分享 | `python web-ui.py --share` |
| `--port PORT` | 指定端口号 | `python web-ui.py --port 8080` |
| `--help` | 显示帮助信息 | `python web-ui.py --help` |

### 图表生成器选项

| 选项 | 描述 | 示例 |
|------|------|------|
| `--model-name` | 模型名称 | `--model-name NeoQuasar-Kronos-base` |
| `--crypto-name` | 加密货币名称 | `--crypto-name btc` |
| `--lookback-steps` | 回望步数 | `--lookback-steps 400` |
| `--prediction-steps` | 预测步数 | `--prediction-steps 120` |
| `--output-dir` | 输出目录 | `--output-dir outputs` |
| `--show` | 在浏览器中打开图表 | `--show` |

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

## 📊 生成的文件

在 `outputs/` 目录中会生成包含配置信息的文件：

### 数据文件
- **`{model}_{crypto}_lb{lookback}_pred{prediction}_{timestamp}.csv`** - 包含预测数据的完整数据集

### 图表文件
1. **`{model}_{crypto}_lb{lookback}_pred{prediction}_price_comparison_{timestamp}.html`** - 价格对比图（实际 vs 预测）
2. **`{model}_{crypto}_lb{lookback}_pred{prediction}_candlestick_{timestamp}.html`** - K线图（OHLC数据）
3. **`{model}_{crypto}_lb{lookback}_pred{prediction}_prediction_accuracy_{timestamp}.html`** - 预测准确度分析
4. **`{model}_{crypto}_lb{lookback}_pred{prediction}_scatter_comparison_{timestamp}.html`** - 散点图对比分析

### 文件名说明
- `{model}` - 模型名称（如：Kronos-mini）
- `{crypto}` - 加密货币名称（如：btc）
- `{lookback}` - 回望步数（如：400）
- `{prediction}` - 预测步数（如：120）
- `{timestamp}` - 生成时间戳（如：20250125_143022）

### 示例文件名
```
Kronos-mini_btc_lb400_pred120_20250125_143022.csv
Kronos-mini_btc_lb400_pred120_price_comparison_20250125_143022.html
Kronos-mini_btc_lb400_pred120_candlestick_20250125_143022.html
```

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
│   ├── prediction_pipeline.py # 预测管道
│   └── chart_generator.py  # 命令行工具
├── data/                   # 数据文件
├── outputs/               # 生成的文件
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

## 🔄 完整工作流程

### 1. 数据准备
```bash
# 确保数据文件在 data/ 目录中
ls data/btc.csv
```

### 2. 运行预测
```bash
# 生成预测数据
uv run python src/prediction_pipeline.py
```

### 3. 查看结果
```bash
# 启动 Web UI 查看交互式图表
uv run python web-ui.py --share

# 或生成静态图表文件
uv run python src/chart_generator.py outputs/最新生成的文件.csv
```

## 🎯 使用场景

- 金融数据分析
- 预测模型评估
- 交易策略回测
- 数据可视化展示
- 时间序列预测研究

## 📄 许可证

MIT License