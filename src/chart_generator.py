#!/usr/bin/env python3
"""
Interactive Chart Generator for Kronos Data
Generates interactive charts comparing predictions vs actual values
"""

import argparse
import sys
from pathlib import Path

# Import the refactored chart generator
from charts import KronosChartGenerator


def main():
    """Main function to run the chart generator"""
    parser = argparse.ArgumentParser(description='Generate interactive charts for Kronos data')
    parser.add_argument('data_file', help='Path to the CSV data file')
    parser.add_argument('--output-dir', default='outputs', help='Output directory for charts')
    parser.add_argument('--show', action='store_true', help='Open charts in browser')

    args = parser.parse_args()

    # Initialize chart generator
    generator = KronosChartGenerator(args.data_file)

    # Load data
    if not generator.load_data():
        sys.exit(1)

    # Generate charts
    print(f"\nGenerating charts...")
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