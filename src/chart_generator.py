#!/usr/bin/env python3
"""
Interactive Chart Generator for Kronos Data
Generates interactive charts comparing predictions vs actual values
"""

import argparse
import sys
from pathlib import Path

# Import the refactored chart generator
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from charts import KronosChartGenerator


def main():
    """Main function to run the chart generator"""
    parser = argparse.ArgumentParser(description='Generate interactive charts for Kronos data')
    parser.add_argument('data_file', help='Path to the CSV data file')
    parser.add_argument('--output-dir', default='outputs', help='Output directory for charts')
    parser.add_argument('--show', action='store_true', help='Open charts in browser')
    parser.add_argument('--model-name', default='kronos', help='Model name for filename')
    parser.add_argument('--crypto-name', help='Crypto name for filename (auto-detected from data file if not provided)')
    parser.add_argument('--lookback-steps', type=int, default=400, help='Lookback steps for filename')
    parser.add_argument('--prediction-steps', type=int, default=120, help='Prediction steps for filename')

    args = parser.parse_args()

    # Create configuration - only use command line args if they're not defaults
    config = {}
    
    # Only override defaults if explicitly provided
    if args.model_name != 'kronos':
        config['model_name'] = args.model_name
    if args.crypto_name:
        config['crypto_name'] = args.crypto_name
    if args.lookback_steps != 400:
        config['lookback_steps'] = args.lookback_steps
    if args.prediction_steps != 120:
        config['prediction_steps'] = args.prediction_steps

    # Initialize chart generator with config
    generator = KronosChartGenerator(args.data_file, config=config)

    # Load data
    if not generator.load_data():
        sys.exit(1)

    # Generate charts
    print("\nGenerating charts...")
    charts = generator.save_charts(args.output_dir)

    print(f"\n✓ Generated {len(charts)} interactive charts:")
    for chart in charts:
        print(f"  - {chart}")

    if args.show:
        for chart_file in charts:
            print(f"Opening: {chart_file}")
            print(f"View chart at: file://{Path(chart_file).absolute()}")


if __name__ == "__main__":
    main()