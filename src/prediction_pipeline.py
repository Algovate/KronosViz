from model import Kronos, KronosTokenizer, KronosPredictor
import torch
import time
import datetime
import os
# matplotlib imports removed - no chart generation needed

print("🚀 Starting Kronos prediction pipeline...")
print("=" * 50)

# Auto-detect the best available device
print("🔍 Detecting available compute device...")
if torch.cuda.is_available():
    device = "cuda:0"
    print("   ✅ CUDA GPU detected and will be used")
elif torch.backends.mps.is_available():
    device = "mps"  # Apple Silicon Mac with Metal Performance Shaders
    print("   ✅ Apple MPS (Metal Performance Shaders) detected and will be used")
else:
    device = "cpu"
    print("   ⚠️  Using CPU (no GPU acceleration available)")

print(f"   📍 Device: {device}")
print()

# Load from Hugging Face Hub
print("📥 Loading models from Hugging Face Hub...")
start_time = time.time()

from pathlib import Path


def get_huggingface_cache_size(hf_model_name):
    """Get the total size of downloaded HuggingFace model files"""
    try:
        # Common HuggingFace cache locations
        cache_dirs = [
            Path.home() / ".cache" / "huggingface" / "hub",
            Path.home() / ".cache" / "huggingface" / "transformers"
        ]

        total_size = 0
        files_found = 0

        # Look for model directories that contain the model name
        model_name_clean = hf_model_name.replace("/", "--")

        for cache_dir in cache_dirs:
            if cache_dir.exists():
                # Find directories that match the model name pattern
                pattern = f"*{model_name_clean}*"
                matching_dirs = list(cache_dir.glob(pattern))

                for model_dir in matching_dirs:
                    if model_dir.is_dir():
                        # Get all files in the model directory
                        for file_path in model_dir.rglob("*"):
                            if file_path.is_file() and not file_path.name.startswith('.'):
                                total_size += file_path.stat().st_size
                                files_found += 1

        if files_found > 0:
            return total_size, files_found
        else:
            return None, 0
    except (OSError, PermissionError):
        return None, 0

print("   🔧 Loading tokenizer...")
tokenizer_name = "NeoQuasar/Kronos-Tokenizer-base"
tokenizer = KronosTokenizer.from_pretrained(tokenizer_name)

# Get tokenizer cache size
tokenizer_size, tokenizer_files = get_huggingface_cache_size(tokenizer_name)
size_info = ""
if tokenizer_size:
    if tokenizer_size > 1024 * 1024:
        size_info = f" ({tokenizer_size / (1024 * 1024):.2f} MB, {tokenizer_files} files)"
    else:
        size_info = f" ({tokenizer_size / 1024:.1f} KB, {tokenizer_files} files)"

print(f"   ✅ Tokenizer loaded successfully [{tokenizer_name}]{size_info}")

print("   🧠 Loading Kronos model...")
model_name = "NeoQuasar/Kronos-mini"
model = Kronos.from_pretrained(model_name)

# Get model cache size
model_size, model_files = get_huggingface_cache_size(model_name)
model_size_info = ""
if model_size:
    if model_size > 1024 * 1024 * 1024:
        model_size_info = f" ({model_size / (1024 * 1024 * 1024):.2f} GB, {model_files} files)"
    else:
        model_size_info = f" ({model_size / (1024 * 1024):.2f} MB, {model_files} files)"

print(f"   ✅ Model loaded successfully [{model_name}]{model_size_info}")

load_time = time.time() - start_time
print(f"   ⏱️  Models loaded in {load_time:.2f} seconds")
print()

# Initialize the predictor
print("⚙️  Initializing predictor...")
predictor = KronosPredictor(model, tokenizer, device=device, max_context=512)
print("   ✅ Predictor initialized and models moved to device")
print()


import pandas as pd

# Load your data
print("📊 Loading and preparing data...")
print("   📁 Reading CSV file...")
df = pd.read_csv("data/btc.csv")  # From project root
print(f"   ✅ Loaded {len(df)} rows of historical data")

print("   📅 Converting timestamps...")
# Convert timestamp from milliseconds to datetime and replace the original timestamp column
df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
# Remove the redundant datetime column
df = df.drop('datetime', axis=1)
print("   ✅ Timestamps converted successfully")

print("   💰 Calculating amount column...")
# Calculate amount as volume * close price (total trading value)
# This represents the total monetary value of trades in this time period
df['amount'] = df['volume'] * df['close']
print("   ✅ Amount column calculated successfully")
print(f"   📊 Amount range: ${df['amount'].min():,.0f} - ${df['amount'].max():,.0f}")

# Show full historical data time range
historical_start = df['timestamp'].iloc[0]
historical_end = df['timestamp'].iloc[-1]
historical_duration = historical_end - historical_start
historical_steps = len(df)
print(f"   📊 Historical data range: {historical_start} → {historical_end}")
print(f"   ⏳ Total historical duration: {historical_duration.days} days, {historical_duration.seconds // 3600} hours ({historical_steps} steps)")

# Define context window and prediction length
lookback = 400
pred_len = 120
print(f"   📋 Configuration: {lookback} lookback steps → {pred_len} prediction steps")

# Prepare inputs for the predictor
print("   🔄 Preparing input sequences...")
x_df = df.loc[:lookback-1, ['open', 'high', 'low', 'close', 'volume', 'amount']]
x_timestamp = df.loc[:lookback-1, 'timestamp']
y_timestamp = df.loc[lookback:lookback+pred_len-1, 'timestamp']

# Show detailed time ranges
lookback_start = x_timestamp.iloc[0]
lookback_end = x_timestamp.iloc[-1]
lookback_duration = lookback_end - lookback_start

forecast_start = y_timestamp.iloc[0]
forecast_end = y_timestamp.iloc[-1]
forecast_duration = forecast_end - forecast_start

print(f"   ✅ Input prepared: {len(x_df)} historical samples")
print()
print("   📈 Time Range Details:")
print(f"      🔍 Lookback window: {lookback_start} → {lookback_end}")
print(f"      ⏱️  Lookback duration: {lookback_duration.days} days, {lookback_duration.seconds // 3600} hours ({len(x_df)} steps)")
print(f"      🔮 Forecast period: {forecast_start} → {forecast_end}")
print(f"      ⏱️  Forecast duration: {forecast_duration.days} days, {forecast_duration.seconds // 3600} hours ({len(y_timestamp)} steps)")
print()

# Generate predictions
print("🔮 Generating predictions...")
print("   🧮 Running inference (this may take a moment)...")
start_pred_time = time.time()

pred_df = predictor.predict(
    df=x_df,
    x_timestamp=x_timestamp,
    y_timestamp=y_timestamp,
    pred_len=pred_len,
    T=1.0,          # Temperature for sampling
    top_p=0.9,      # Nucleus sampling probability
    sample_count=1  # Number of forecast paths to generate and average
)

pred_time = time.time() - start_pred_time
print(f"   ✅ Predictions generated in {pred_time:.2f} seconds")
print()

print("🎯 Results Summary:")
print("=" * 50)
total_time = time.time() - start_time
print(f"⏱️  Total execution time: {total_time:.2f} seconds")
print(f"📊 Predicted {len(pred_df)} future time steps")
print()
print("📈 Time Range Summary:")
print(f"   🗄️  Historical data: {historical_start} → {historical_end} ({historical_duration.days}d {historical_duration.seconds // 3600}h, {historical_steps} steps)")
print(f"   🔍 Used for context: {lookback_start} → {lookback_end} ({lookback_duration.days}d {lookback_duration.seconds // 3600}h, {len(x_df)} steps)")
print(f"   🔮 Forecasted period: {forecast_start} → {forecast_end} ({forecast_duration.days}d {forecast_duration.seconds // 3600}h, {len(pred_df)} steps)")
print()
print("📈 Forecasted Data (first 5 rows):")
print(pred_df.head())
print()

# 6. Prepare Output Directory
# Create output directory if it doesn't exist
output_dir = "outputs"
if not os.path.exists(output_dir):
    os.makedirs(output_dir)
    print(f"   📁 Created output directory: {output_dir}")

# Generate timestamp for unique filename
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

# 7. Save Combined Data
print("💾 Saving combined data...")
print("   📋 Preparing time-aligned dataset...")

# Create comprehensive dataset with predictions as additional columns
# Strategy: Merge predictions with historical data at matching timestamps

# Start with complete historical dataset - ensure clean state
full_dataset = df.copy()

# Reset index to ensure timestamps is only a column, not an index
if full_dataset.index.name == 'timestamps' or 'timestamps' in str(full_dataset.index.names):
    full_dataset = full_dataset.reset_index()

# No need for data_type and phase columns anymore since:
# - Row position indicates lookback context (first 400 rows)
# - predicted_* columns indicate forecast availability
# - All data is essentially historical with optional predictions

# Prepare prediction data with aligned timestamps
pred_part = pred_df.copy()
pred_part['timestamp'] = y_timestamp.values

# Ensure pred_part also has clean state (no index issues)
if pred_part.index.name == 'timestamp' or 'timestamp' in str(pred_part.index.names):
    pred_part = pred_part.reset_index(drop=True)

# Rename prediction columns to avoid conflicts
pred_columns_map = {}
for col in ['open', 'high', 'low', 'close', 'volume']:
    if col in pred_part.columns:
        pred_columns_map[col] = f'predicted_{col}'

# Add amount column if missing
if 'amount' not in pred_part.columns:
    pred_part['amount'] = 0

# Add predicted_amount column
if 'amount' in pred_part.columns:
    pred_columns_map['amount'] = 'predicted_amount'

# Rename prediction columns
pred_part = pred_part.rename(columns=pred_columns_map)

# Debug: Check data state before merge
print(f"   🔍 Debug - full_dataset shape: {full_dataset.shape}")
print(f"   🔍 Debug - full_dataset index: {full_dataset.index.name}")
print(f"   🔍 Debug - pred_part shape: {pred_part.shape}")
print(f"   🔍 Debug - pred_part index: {pred_part.index.name}")

# Merge predictions with historical data based on timestamps
# Use left join to keep all historical data, add predictions where available
try:
    full_dataset = pd.merge(
        full_dataset,
        pred_part[['timestamp'] + list(pred_columns_map.values())],
        on='timestamp',
        how='left'
    )
    print("   ✅ Data merge completed successfully")
except (ValueError, KeyError, TypeError) as e:
    print(f"   ❌ Merge failed: {str(e)}")
    # Fallback: ensure both dataframes have clean state
    full_dataset = full_dataset.reset_index(drop=True)
    pred_part = pred_part.reset_index(drop=True)

    full_dataset = pd.merge(
        full_dataset,
        pred_part[['timestamp'] + list(pred_columns_map.values())],
        on='timestamp',
        how='left'
    )
    print("   ✅ Data merge completed with fallback method")

# No need to mark prediction rows - the predicted_* columns are self-explanatory

# Sort by timestamp to ensure proper time alignment
full_dataset = full_dataset.sort_values('timestamp').reset_index(drop=True)

# Generate filename for combined data
data_filename = f"kronos_combined_data_{timestamp}.csv"
data_path = os.path.join(output_dir, data_filename)

# Save to CSV
full_dataset.to_csv(data_path, index=False)

print(f"   ✅ Combined data saved to: {data_path}")

# Provide summary statistics
total_rows = len(full_dataset)
lookback_rows = lookback  # First N rows used for context
historical_only_rows = total_rows - lookback_rows

# Count rows with prediction data (non-null predicted columns)
pred_columns = [col for col in full_dataset.columns if col.startswith('predicted_')]
rows_with_predictions = len(full_dataset[full_dataset[pred_columns].notna().any(axis=1)])

print("   📊 Data summary:")
print(f"      🗄️  Total historical data: {total_rows} rows")
print(f"      🔍 Lookback context (first {lookback} rows): {lookback_rows} rows")
print(f"      📈 Pure historical (remaining): {historical_only_rows} rows")
print(f"      🔮 Rows with predictions: {rows_with_predictions} rows")
print(f"      📋 Prediction columns: {len(pred_columns)} columns ({', '.join(pred_columns)})")

# Show time range of saved data
start_time_data = full_dataset['timestamp'].min()
end_time_data = full_dataset['timestamp'].max()
time_span = end_time_data - start_time_data
print(f"   ⏰ Time span: {start_time_data} → {end_time_data}")
print(f"   📅 Duration: {time_span.days} days, {time_span.seconds // 3600} hours")

# Get file size
file_size_kb = os.path.getsize(data_path) / 1024
print(f"   📏 File size: {file_size_kb:.2f} KB")
print()

# 8. Show prediction statistics
print("📊 Calculating prediction metrics...")

# Show prediction statistics
prediction_data = full_dataset[full_dataset['predicted_open'].notna()]
if len(prediction_data) > 0:
    mae = abs(prediction_data['predicted_open'] - prediction_data['open']).mean()
    rmse = ((prediction_data['predicted_open'] - prediction_data['open']) ** 2).mean() ** 0.5
    print("   📈 Open price prediction metrics:")
    print(f"      MAE (Mean Absolute Error): {mae:.4f}")
    print(f"      RMSE (Root Mean Square Error): {rmse:.4f}")
else:
    print("   ⚠️  No prediction data available for metrics calculation")