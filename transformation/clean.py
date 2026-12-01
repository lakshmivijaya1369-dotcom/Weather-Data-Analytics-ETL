"""Clean hourly observations and aggregate them into daily city metrics."""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import DATA_DIR

NUMERIC_COLUMNS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
]

def transform_weather(input_path=None, output_path=None):
    input_path = Path(input_path) if input_path else DATA_DIR / "raw_weather.csv"
    output_path = Path(output_path) if output_path else DATA_DIR / "cleaned_daily_weather.csv"

    if not input_path.exists():
        raise FileNotFoundError(f"Raw file not found: {input_path}. Run extraction first.")

    df = pd.read_csv(input_path)
    original_count = len(df)
    print(f"Starting transformation with {original_count} hourly rows.")

    required = {"city", "timestamp", *NUMERIC_COLUMNS}
    missing_columns = required.difference(df.columns)
    if missing_columns:
        raise ValueError(f"Raw data is missing columns: {sorted(missing_columns)}")

    # Standardize text and datetime fields.
    df["city"] = df["city"].astype("string").str.strip().str.title()
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["city", "timestamp"])
    df = df[df["city"] != ""]

    # Convert measurements to numeric. Invalid text becomes missing.
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # Remove duplicate city/time observations.
    before_duplicates = len(df)
    df = df.drop_duplicates(subset=["city", "timestamp"], keep="last")
    duplicates_removed = before_duplicates - len(df)

    # Apply measurement validation rules; invalid values become missing.
    df.loc[~df["temperature_2m"].between(-90, 60), "temperature_2m"] = float("nan")
    df.loc[~df["relative_humidity_2m"].between(0, 100), "relative_humidity_2m"] = float("nan")
    df.loc[df["precipitation"] < 0, "precipitation"] = float("nan")
    df.loc[df["wind_speed_10m"] < 0, "wind_speed_10m"] = float("nan")

    # Fill only short gaps (up to two consecutive hourly values) within each city.
    df = df.sort_values(["city", "timestamp"]).copy()
    for column in NUMERIC_COLUMNS:
        df[column] = df.groupby("city", group_keys=False)[column].transform(
            lambda series: series.interpolate(limit=2, limit_area="inside")
        )

    # Drop observations where every weather measurement is still missing.
    df = df.dropna(subset=NUMERIC_COLUMNS, how="all")
    if df.empty:
        raise RuntimeError("No valid observations remain after cleaning.")

    # Aggregate hourly data to one row per city and calendar date.
    df["observation_date"] = df["timestamp"].dt.date
    daily = (
        df.groupby(["city", "observation_date"], as_index=False)
        .agg(
            avg_temperature_c=("temperature_2m", "mean"),
            avg_humidity_pct=("relative_humidity_2m", "mean"),
            total_precipitation_mm=("precipitation", "sum"),
            max_wind_speed_kmh=("wind_speed_10m", "max"),
        )
    )

    # Round measurements for readable storage and reporting.
    metric_columns = [
        "avg_temperature_c",
        "avg_humidity_pct",
        "total_precipitation_mm",
        "max_wind_speed_kmh",
    ]
    daily[metric_columns] = daily[metric_columns].round(2)
    daily["observation_date"] = pd.to_datetime(daily["observation_date"]).dt.date

    daily.to_csv(output_path, index=False)
    print(f"Duplicates removed: {duplicates_removed}")
    print(f"Clean hourly rows retained: {len(df)}")
    print(f"Daily records created: {len(daily)}")
    print(f"Saved cleaned data: {output_path}")
    print("\nPreview:")
    print(daily.head(10).to_string(index=False))
    return daily

if __name__ == "__main__":
    transform_weather()
