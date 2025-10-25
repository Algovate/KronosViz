"""
Plot creation utilities for different chart types
"""

import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from typing import Optional
import pandas as pd


class PlotCreator:
    """Creates different types of plots"""

    def __init__(self, df: pd.DataFrame, has_predictions: bool):
        self.df = df
        self.has_predictions = has_predictions

    def create_price_comparison_chart(self) -> go.Figure:
        """Create interactive price comparison chart (actual vs predicted)"""
        if not self.has_predictions:
            return self.create_historical_price_chart()

        timestamps = self.df['timestamp'].values

        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Price Comparison (Open/Close)', 'Volume Comparison'),
            vertical_spacing=0.1,
            row_heights=[0.7, 0.3]
        )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['close'],
                mode='lines',
                name='Actual Close',
                line=dict(color='blue', width=2)
            ),
            row=1, col=1
        )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['open'],
                mode='lines',
                name='Actual Open',
                line=dict(color='lightblue', width=1)
            ),
            row=1, col=1
        )

        if 'predicted_close' in self.df.columns:
            fig.add_trace(
                go.Scatter(
                    x=timestamps,
                    y=self.df['predicted_close'],
                    mode='lines',
                    name='Predicted Close',
                    line=dict(color='red', width=2, dash='dash')
                ),
                row=1, col=1
            )

        if 'predicted_open' in self.df.columns:
            fig.add_trace(
                go.Scatter(
                    x=timestamps,
                    y=self.df['predicted_open'],
                    mode='lines',
                    name='Predicted Open',
                    line=dict(color='orange', width=1, dash='dash')
                ),
                row=1, col=1
            )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['volume'],
                mode='lines',
                name='Actual Volume',
                line=dict(color='green', width=2)
            ),
            row=2, col=1
        )

        if 'predicted_volume' in self.df.columns:
            fig.add_trace(
                go.Scatter(
                    x=timestamps,
                    y=self.df['predicted_volume'],
                    mode='lines',
                    name='Predicted Volume',
                    line=dict(color='purple', width=2, dash='dash')
                ),
                row=2, col=1
            )

        fig.update_layout(
            title='Kronos Price Prediction vs Actual',
            height=800,
            width=None,
            showlegend=True,
            hovermode='x unified',
            margin=dict(l=50, r=50, t=80, b=50),
            autosize=True
        )

        fig.update_xaxes(title_text="Time", row=2, col=1)
        fig.update_yaxes(title_text="Price", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)

        return fig

    def create_historical_price_chart(self) -> go.Figure:
        """Create historical price chart when no predictions are available"""
        timestamps = self.df['timestamp'].values
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Price History', 'Volume History'),
            vertical_spacing=0.1,
            row_heights=[0.7, 0.3]
        )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['close'],
                mode='lines',
                name='Close Price',
                line=dict(color='blue', width=2)
            ),
            row=1, col=1
        )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['open'],
                mode='lines',
                name='Open Price',
                line=dict(color='lightblue', width=1)
            ),
            row=1, col=1
        )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['high'],
                mode='lines',
                name='High Price',
                line=dict(color='green', width=1)
            ),
            row=1, col=1
        )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['low'],
                mode='lines',
                name='Low Price',
                line=dict(color='red', width=1)
            ),
            row=1, col=1
        )

        fig.add_trace(
            go.Scatter(
                x=timestamps,
                y=self.df['volume'],
                mode='lines',
                name='Volume',
                line=dict(color='purple', width=2)
            ),
            row=2, col=1
        )

        fig.update_layout(
            title='Kronos Historical Price Data',
            height=800,
            width=None,
            showlegend=True,
            hovermode='x unified',
            margin=dict(l=50, r=50, t=80, b=50),
            autosize=True
        )

        fig.update_xaxes(title_text="Time", row=2, col=1)
        fig.update_yaxes(title_text="Price", row=1, col=1)
        fig.update_yaxes(title_text="Volume", row=2, col=1)

        return fig

    def create_candlestick_chart(self) -> go.Figure:
        """Create candlestick chart for OHLC data"""
        timestamps = self.df['timestamp'].values
        
        fig = go.Figure()

        fig.add_trace(go.Candlestick(
            x=timestamps,
            open=self.df['open'],
            high=self.df['high'],
            low=self.df['low'],
            close=self.df['close'],
            name="Price"
        ))

        if self.has_predictions and 'predicted_close' in self.df.columns:
            fig.add_trace(go.Scatter(
                x=timestamps,
                y=self.df['predicted_close'],
                mode='lines',
                name='Predicted Close',
                line=dict(color='red', width=2, dash='dash')
            ))

        fig.update_layout(
            title='Kronos OHLC Candlestick Chart',
            yaxis_title='Price',
            xaxis_title='Time',
            height=600,
            width=None,
            margin=dict(l=50, r=50, t=80, b=50),
            autosize=True,
            xaxis=dict(
                rangeslider=dict(visible=False),
                showgrid=True,
                gridwidth=1,
                gridcolor='lightgray'
            ),
            yaxis=dict(
                showgrid=True,
                gridwidth=1,
                gridcolor='lightgray'
            )
        )

        return fig

    def create_prediction_accuracy_chart(self) -> Optional[go.Figure]:
        """Create chart showing prediction accuracy metrics"""
        if not self.has_predictions:
            return None

        # Calculate accuracy metrics
        metrics = {}
        prediction_cols = ['predicted_open', 'predicted_high', 'predicted_low', 'predicted_close']
        actual_cols = ['open', 'high', 'low', 'close']

        for pred_col, actual_col in zip(prediction_cols, actual_cols):
            if pred_col in self.df.columns and actual_col in self.df.columns:
                # Remove NaN values for calculation
                mask = self.df[pred_col].notna() & self.df[actual_col].notna()
                if mask.any():
                    pred_values = self.df.loc[mask, pred_col]
                    actual_values = self.df.loc[mask, actual_col]

                    # Calculate MAPE (Mean Absolute Percentage Error)
                    mape = np.mean(np.abs((actual_values - pred_values) / actual_values)) * 100
                    metrics[actual_col] = mape

        if not metrics:
            return None

        # Create bar chart for accuracy metrics
        fig = go.Figure(data=[
            go.Bar(
                x=list(metrics.keys()),
                y=list(metrics.values()),
                marker_color=['red', 'green', 'blue', 'orange'][:len(metrics)]
            )
        ])

        fig.update_layout(
            title='Prediction Accuracy (MAPE %)',
            xaxis_title='Price Type',
            yaxis_title='Mean Absolute Percentage Error (%)',
            height=400,
            width=None,
            margin=dict(l=50, r=50, t=80, b=50),
            autosize=True
        )

        return fig

    def create_scatter_comparison(self) -> Optional[go.Figure]:
        """Create scatter plot comparing actual vs predicted values"""
        if not self.has_predictions:
            return None

        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Open Price', 'High Price', 'Low Price', 'Close Price'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )

        price_types = ['open', 'high', 'low', 'close']
        positions = [(1, 1), (1, 2), (2, 1), (2, 2)]

        for price_type, (row, col) in zip(price_types, positions):
            pred_col = f'predicted_{price_type}'

            if pred_col in self.df.columns:
                # Remove NaN values
                mask = self.df[pred_col].notna() & self.df[price_type].notna()
                if mask.any():
                    actual_values = self.df.loc[mask, price_type]
                    pred_values = self.df.loc[mask, pred_col]

                    fig.add_trace(
                        go.Scatter(
                            x=actual_values,
                            y=pred_values,
                            mode='markers',
                            name=f'{price_type.title()} Prediction',
                            marker=dict(size=4, opacity=0.6)
                        ),
                        row=row, col=col
                    )

                    # Add perfect prediction line
                    min_val = min(actual_values.min(), pred_values.min())
                    max_val = max(actual_values.max(), pred_values.max())
                    fig.add_trace(
                        go.Scatter(
                            x=[min_val, max_val],
                            y=[min_val, max_val],
                            mode='lines',
                            name='Perfect Prediction',
                            line=dict(dash='dash', color='red'),
                            showlegend=(row==1 and col==1)
                        ),
                        row=row, col=col
                    )

        fig.update_layout(
            title='Actual vs Predicted Values Scatter Plot',
            height=600,
            width=None,
            showlegend=True,
            margin=dict(l=50, r=50, t=80, b=50),
            autosize=True
        )

        return fig
