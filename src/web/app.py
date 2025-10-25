"""
Simplified Gradio Web UI Application
"""

import gradio as gr
from pathlib import Path
from typing import Optional, Tuple, Any
import os
import glob

from charts import KronosChartGenerator


class SimpleChartViewer:
    """Simplified web interface for chart viewing"""

    def __init__(self):
        self.chart_generator: Optional[KronosChartGenerator] = None
        self.output_dir = "outputs"

    def get_available_data_files(self) -> list:
        """Get list of available data files in outputs directory"""
        if not os.path.exists(self.output_dir):
            return []

        csv_files = glob.glob(os.path.join(self.output_dir, "*.csv"))
        file_options = []
        for file_path in sorted(csv_files, key=os.path.getmtime, reverse=True):
            filename = os.path.basename(file_path)
            file_options.append((filename, file_path))

        return file_options

    def load_data(self, dropdown_file: str, uploaded_file: str) -> Tuple[str, Any, Any, Any, Any]:
        """Load data and generate all charts"""
        try:
            file_path = None
            if dropdown_file:
                file_path = dropdown_file
            elif uploaded_file:
                file_path = uploaded_file

            if not file_path:
                return "请选择数据文件或上传文件", None, None, None, None

            self.chart_generator = KronosChartGenerator(file_path)
            if not self.chart_generator.load_data():
                return "数据加载失败", None, None, None, None

            price_chart = self.chart_generator.create_chart("价格对比图")
            candlestick_chart = self.chart_generator.create_chart("K线图")
            accuracy_chart = self.chart_generator.create_chart("预测准确度分析")
            scatter_chart = self.chart_generator.create_chart("散点图对比")

            df = self.chart_generator.df
            info = f"""
📊 数据概要信息

📈 基本信息:
• 总记录数: {len(df):,} 条
• 时间范围: {df['timestamp'].min()} 到 {df['timestamp'].max()}
• 数据列数: {len(df.columns)} 列

💰 价格统计:
• 开盘价: ${df['open'].min():.2f} - ${df['open'].max():.2f}
• 收盘价: ${df['close'].min():.2f} - ${df['close'].max():.2f}
• 最高价: ${df['high'].min():.2f} - ${df['high'].max():.2f}
• 最低价: ${df['low'].min():.2f} - ${df['low'].max():.2f}

📊 成交量统计:
• 平均成交量: {df['volume'].mean():.2f}
• 最大成交量: {df['volume'].max():.2f}
• 最小成交量: {df['volume'].min():.2f}

🔮 预测数据: {'✅ 包含' if self.chart_generator.has_predictions else '❌ 不包含'}
            """.strip()

            return info, price_chart, candlestick_chart, accuracy_chart, scatter_chart

        except Exception as e:
            return f"错误: {str(e)}", None, None, None, None



def create_app() -> gr.Blocks:
    """Create the simplified Gradio application"""
    viewer = SimpleChartViewer()

    with gr.Blocks(
        title="KronosViz",
        theme=gr.themes.Soft()
    ) as interface:

        gr.Markdown("# 📊 KronosViz")

        with gr.Row():
            # Left panel
            with gr.Column(scale=1):
                # File selection section
                gr.Markdown("### 📁 选择数据文件")

                # Dropdown for existing files
                file_dropdown = gr.Dropdown(
                    label="现有数据文件",
                    choices=viewer.get_available_data_files(),
                    value=None,
                    interactive=True,
                    info="选择已生成的预测数据文件"
                )

                # File upload for custom files
                file_input = gr.File(
                    label="或上传自定义文件",
                    file_types=[".csv"]
                )

                load_btn = gr.Button("加载数据", variant="primary")

                status = gr.Textbox(
                    label="数据概要",
                    interactive=False,
                    lines=15,
                    max_lines=20
                )

                # Chart explanations
                gr.Markdown("""
                ## 📊 图表说明

                **📈 价格对比分析：**
                - 显示实际价格（蓝色实线）与预测价格（红色虚线）的对比
                - 上方图表：开盘价和收盘价的对比，下方图表：成交量的对比
                - 实线与虚线越接近，预测准确性越高

                **🕯️ K线图分析：**
                - 传统OHLC蜡烛图，绿色蜡烛：上涨，红色蜡烛：下跌
                - 红色虚线：预测收盘价
                - 蜡烛实体大小反映价格波动幅度

                **📊 准确度分析：**
                - MAPE指标显示预测准确度，柱状图高度越低，预测准确度越高
                - MAPE < 5%：非常准确，5-10%：较为准确，> 10%：有待提高

                **📉 散点图对比：**
                - 4个子图显示不同价格类型的预测对比
                - 点越接近红色对角线，预测越准确
                """)

            # Right panel
            with gr.Column(scale=3):
                with gr.Tabs():
                    with gr.Tab("价格对比"):
                        price_plot = gr.Plot(container=True, scale=1)

                    with gr.Tab("K线图"):
                        candlestick_plot = gr.Plot(container=True, scale=1)

                    with gr.Tab("准确度分析"):
                        accuracy_plot = gr.Plot(container=True, scale=1)

                    with gr.Tab("散点图对比"):
                        scatter_plot = gr.Plot(container=True, scale=1)

        # Event handlers
        load_btn.click(
            fn=viewer.load_data,
            inputs=[file_dropdown, file_input],
            outputs=[status, price_plot, candlestick_plot, accuracy_plot, scatter_plot]
        )

    return interface