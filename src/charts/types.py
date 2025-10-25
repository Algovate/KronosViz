"""
Chart type definitions and enums
"""

from enum import Enum
from typing import List


class ChartType(Enum):
    """Available chart types"""
    PRICE_COMPARISON = "价格对比图"
    CANDLESTICK = "K线图"
    PREDICTION_ACCURACY = "预测准确度分析"
    SCATTER_COMPARISON = "散点图对比"
    ALL_CHARTS = "所有图表"


class DataStatus(Enum):
    """Data loading status"""
    LOADING = "loading"
    LOADED = "loaded"
    ERROR = "error"
    NO_DATA = "no_data"


def get_available_chart_types(has_predictions: bool = False) -> List[ChartType]:
    """Get available chart types based on data status"""
    base_types = [ChartType.PRICE_COMPARISON, ChartType.CANDLESTICK]
    
    if has_predictions:
        base_types.extend([
            ChartType.PREDICTION_ACCURACY,
            ChartType.SCATTER_COMPARISON,
            ChartType.ALL_CHARTS
        ])
    
    return base_types
