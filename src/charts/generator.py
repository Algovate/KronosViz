"""
Main chart generator class
"""

from pathlib import Path
from typing import List, Optional
import plotly.graph_objects as go

from .data_loader import DataLoader
from .plot_creator import PlotCreator
from .types import ChartType, get_available_chart_types


class KronosChartGenerator:
    """Interactive chart generator for Kronos financial data"""

    def __init__(self, data_file: str):
        """Initialize with data file path"""
        self.data_file = Path(data_file)
        self.data_loader = DataLoader()
        self.plot_creator: Optional[PlotCreator] = None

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

    def save_charts(self, output_dir: str = 'outputs') -> List[str]:
        """Generate and save all charts"""
        if not self.data_loader.is_loaded() or not self.plot_creator:
            return []

        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True)

        charts = []

        # Main comparison chart
        print("Generating price comparison chart...")
        main_chart = self.plot_creator.create_price_comparison_chart()
        if main_chart:
            main_file = output_path / 'kronos_price_comparison.html'
            main_chart.write_html(str(main_file))
            charts.append(str(main_file))
            print(f"✓ Saved: {main_file}")

        # Candlestick chart
        print("Generating candlestick chart...")
        candlestick_chart = self.plot_creator.create_candlestick_chart()
        if candlestick_chart:
            candlestick_file = output_path / 'kronos_candlestick.html'
            candlestick_chart.write_html(str(candlestick_file))
            charts.append(str(candlestick_file))
            print(f"✓ Saved: {candlestick_file}")

        # Prediction accuracy chart
        if self.has_predictions:
            print("Generating accuracy chart...")
            accuracy_chart = self.plot_creator.create_prediction_accuracy_chart()
            if accuracy_chart:
                accuracy_file = output_path / 'kronos_prediction_accuracy.html'
                accuracy_chart.write_html(str(accuracy_file))
                charts.append(str(accuracy_file))
                print(f"✓ Saved: {accuracy_file}")

            # Scatter comparison
            print("Generating scatter comparison...")
            scatter_chart = self.plot_creator.create_scatter_comparison()
            if scatter_chart:
                scatter_file = output_path / 'kronos_scatter_comparison.html'
                scatter_chart.write_html(str(scatter_file))
                charts.append(str(scatter_file))
                print(f"✓ Saved: {scatter_file}")

        return charts
