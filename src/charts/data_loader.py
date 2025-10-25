"""
Data loading and validation utilities
"""

import pandas as pd
from pathlib import Path
from typing import Tuple, Optional
from .types import DataStatus


class DataLoader:
    """Handles data loading and validation"""

    def __init__(self):
        self.df: Optional[pd.DataFrame] = None
        self.has_predictions: bool = False
        self.status: DataStatus = DataStatus.NO_DATA

    def load_data(self, data_file: str) -> Tuple[bool, str]:
        """Load and validate data from file"""
        try:
            self.df = pd.read_csv(data_file)
            print(f"✓ Loaded {len(self.df)} rows from {data_file}")

            # Check for prediction data
            prediction_cols = [
                'predicted_open', 'predicted_high', 'predicted_low',
                'predicted_close', 'predicted_volume', 'predicted_amount'
            ]

            self.has_predictions = any(
                self.df[col].notna().any() for col in prediction_cols
                if col in self.df.columns
            )

            if self.has_predictions:
                print("✓ Found prediction data")
                message = "数据加载成功，包含预测数据"
            else:
                print("⚠ No prediction data found - will generate historical charts only")
                message = "数据加载成功，仅包含历史数据"

            # Convert timestamp to datetime
            if 'timestamp' in self.df.columns:
                self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
                self.df = self.df.sort_values('timestamp')

            self.status = DataStatus.LOADED
            return True, message

        except Exception as e:
            error_msg = f"数据加载失败: {str(e)}"
            print(f"✗ {error_msg}")
            self.status = DataStatus.ERROR
            return False, error_msg

    def get_data_info(self) -> str:
        """Get formatted data information"""
        if self.df is None:
            return "未加载数据"

        info = f"""
        ✅ 数据概览:

        📊 基本信息:
        - 总行数: {len(self.df):,}
        - 时间范围: {self.df['timestamp'].min()} 到 {self.df['timestamp'].max()}
        - 包含预测数据: {'是' if self.has_predictions else '否'}

        📈 价格统计:
        - 开盘价范围: ${self.df['open'].min():.2f} - ${self.df['open'].max():.2f}
        - 收盘价范围: ${self.df['close'].min():.2f} - ${self.df['close'].max():.2f}
        - 平均成交量: {self.df['volume'].mean():.2f}
        """
        return info.strip()

    def is_loaded(self) -> bool:
        """Check if data is loaded"""
        return self.status == DataStatus.LOADED and self.df is not None
