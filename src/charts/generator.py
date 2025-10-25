"""
Main chart generator class
"""

from pathlib import Path
from typing import List, Optional, Dict, Any
import plotly.graph_objects as go
import datetime

from .data_loader import DataLoader
from .plot_creator import PlotCreator
from .types import ChartType, get_available_chart_types


class KronosChartGenerator:
    """Interactive chart generator for Kronos financial data"""

    def __init__(self, data_file: str, config: Optional[Dict[str, Any]] = None):
        """Initialize with data file path and optional configuration"""
        self.data_file = Path(data_file)
        self.data_loader = DataLoader()
        self.plot_creator: Optional[PlotCreator] = None
        self.config = config or {}
        
        # Try to extract config from filename if not provided
        if not self.config:
            self.config = self._extract_config_from_filename()

    def _extract_config_from_filename(self) -> Dict[str, Any]:
        """Extract configuration from filename pattern"""
        filename = self.data_file.stem  # Get filename without extension
        
        # Pattern: {model}_{crypto}_lb{lookback}_pred{prediction}_{timestamp}
        import re
        
        # Try to match the pattern: NeoQuasar-Kronos-base_btc_lb400_pred120_20251025_210117
        pattern = r'([^_]+)_([^_]+)_lb(\d+)_pred(\d+)_(\d{8}_\d{6})'
        match = re.match(pattern, filename)
        
        if match:
            model_name, crypto_name, lookback_steps, prediction_steps, timestamp = match.groups()
            return {
                'model_name': model_name,
                'crypto_name': crypto_name,
                'lookback_steps': lookback_steps,
                'prediction_steps': prediction_steps,
                'timestamp': timestamp
            }
        
        # Fallback to defaults
        return {
            'model_name': 'kronos',
            'crypto_name': 'data',
            'lookback_steps': '400',
            'prediction_steps': '120'
        }

    def load_data(self) -> bool:
        """Load and validate the data"""
        success, _ = self.data_loader.load_data(str(self.data_file))
        if success:
            self.plot_creator = PlotCreator(
                self.data_loader.df,
                self.data_loader.has_predictions
            )
        return success

    @property
    def df(self):
        """Get the loaded dataframe"""
        return self.data_loader.df

    @property
    def has_predictions(self) -> bool:
        """Check if data has predictions"""
        return self.data_loader.has_predictions

    def get_data_info(self) -> str:
        """Get formatted data information"""
        return self.data_loader.get_data_info()

    def get_available_chart_types(self) -> List[str]:
        """Get available chart types based on data"""
        if not self.data_loader.is_loaded():
            return []

        chart_types = get_available_chart_types(self.has_predictions)
        return [chart_type.value for chart_type in chart_types]

    def _generate_filename(self, chart_type: str, timestamp: Optional[str] = None) -> str:
        """Generate filename with configuration info"""
        if not timestamp:
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Extract configuration parameters
        model_name = self.config.get('model_name', 'kronos')
        crypto_name = self.config.get('crypto_name', 'data')
        lookback_steps = self.config.get('lookback_steps', '400')
        prediction_steps = self.config.get('prediction_steps', '120')
        
        # Clean model name for filename (remove special characters)
        clean_model_name = model_name.replace("/", "-").replace("_", "-")
        
        # Create base filename with config info
        base_name = f"{clean_model_name}_{crypto_name}_lb{lookback_steps}_pred{prediction_steps}"
        
        # Map chart types to descriptive names
        chart_mapping = {
            '价格对比图': 'price_comparison',
            'K线图': 'candlestick', 
            '预测准确度分析': 'prediction_accuracy',
            '散点图对比': 'scatter_comparison'
        }
        
        chart_suffix = chart_mapping.get(chart_type, chart_type.lower().replace(' ', '_'))
        
        return f"{base_name}_{chart_suffix}_{timestamp}.html"

    def create_chart(self, chart_type: str) -> Optional[go.Figure]:
        """Create a specific chart type"""
        if not self.data_loader.is_loaded() or not self.plot_creator:
            return None

        try:
            if chart_type == ChartType.PRICE_COMPARISON.value:
                return self.plot_creator.create_price_comparison_chart()
            elif chart_type == ChartType.CANDLESTICK.value:
                return self.plot_creator.create_candlestick_chart()
            elif chart_type == ChartType.PREDICTION_ACCURACY.value:
                return self.plot_creator.create_prediction_accuracy_chart()
            elif chart_type == ChartType.SCATTER_COMPARISON.value:
                return self.plot_creator.create_scatter_comparison()
            else:
                return None
        except Exception as e:
            print(f"Error creating chart {chart_type}: {e}")
            return None

    def save_charts(self, output_dir: str = 'outputs', timestamp: Optional[str] = None) -> List[str]:
        """Generate and save all charts with configuration-based filenames"""
        if not self.data_loader.is_loaded() or not self.plot_creator:
            return []

        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        charts = []

        # Main comparison chart
        print("Generating price comparison chart...")
        main_chart = self.plot_creator.create_price_comparison_chart()
        if main_chart:
            main_filename = self._generate_filename('价格对比图', timestamp)
            main_file = output_path / main_filename
            main_chart.write_html(str(main_file))
            charts.append(str(main_file))
            print(f"✓ Saved: {main_file}")

        # Candlestick chart
        print("Generating candlestick chart...")
        candlestick_chart = self.plot_creator.create_candlestick_chart()
        if candlestick_chart:
            candlestick_filename = self._generate_filename('K线图', timestamp)
            candlestick_file = output_path / candlestick_filename
            candlestick_chart.write_html(str(candlestick_file))
            charts.append(str(candlestick_file))
            print(f"✓ Saved: {candlestick_file}")

        # Prediction accuracy chart
        if self.has_predictions:
            print("Generating accuracy chart...")
            accuracy_chart = self.plot_creator.create_prediction_accuracy_chart()
            if accuracy_chart:
                accuracy_filename = self._generate_filename('预测准确度分析', timestamp)
                accuracy_file = output_path / accuracy_filename
                accuracy_chart.write_html(str(accuracy_file))
                charts.append(str(accuracy_file))
                print(f"✓ Saved: {accuracy_file}")

            # Scatter comparison
            print("Generating scatter comparison...")
            scatter_chart = self.plot_creator.create_scatter_comparison()
            if scatter_chart:
                scatter_filename = self._generate_filename('散点图对比', timestamp)
                scatter_file = output_path / scatter_filename
                scatter_chart.write_html(str(scatter_file))
                charts.append(str(scatter_file))
                print(f"✓ Saved: {scatter_file}")

        return charts
