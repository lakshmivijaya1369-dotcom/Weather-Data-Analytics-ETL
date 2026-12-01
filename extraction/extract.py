"""Extract hourly historical weather data from Open-Meteo."""
import json
import sys
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import API_URL, CITIES, DATA_DIR, HOURLY_VARIABLES, get_date_range

def extract_weather():
    start_date, end_date = get_date_range()
    all_rows = []
    raw_responses = []

    print(f"Extracting weather data from {start_date} to {end_date}...")
    for city in CITIES:
        params = {
            "latitude": city["latitude"],
            "longitude": city["longitude"],
            "start_date": start_date,
            "end_date": end_date,
            "hourly": ",".join(HOURLY_VARIABLES),
            "timezone": "Asia/Kolkata",
        }
        print(f"  Requesting {city['city']}...")
        response = requests.get(API_URL, params=params, timeout=45)
        response.raise_for_status()
        payload = response.json()
        if "hourly" not in payload or "time" not in payload["hourly"]:
            raise ValueError(f"API response for {city['city']} did not contain hourly time data.")
        raw_responses.append({"city": city, "response": payload})

        hourly = payload["hourly"]
        times = hourly["time"]
        for index, timestamp in enumerate(times):
            row = {
                "city": city["city"],
                "latitude": city["latitude"],
                "longitude": city["longitude"],
                "timestamp": timestamp,
            }
            for variable in HOURLY_VARIABLES:
                values = hourly.get(variable, [])
                row[variable] = values[index] if index < len(values) else None
            all_rows.append(row)

    if not all_rows:
        raise RuntimeError("The API returned no hourly weather observations.")

    raw_json_path = DATA_DIR / "raw_weather.json"
    raw_csv_path = DATA_DIR / "raw_weather.csv"
    with raw_json_path.open("w", encoding="utf-8") as file:
        json.dump(raw_responses, file, indent=2)
    raw_df = pd.DataFrame(all_rows)
    raw_df.to_csv(raw_csv_path, index=False)

    print(f"Extraction complete: {len(raw_df)} hourly rows.")
    print(f"Saved raw JSON: {raw_json_path}")
    print(f"Saved raw CSV:  {raw_csv_path}")
    return raw_df

if __name__ == "__main__":
    extract_weather()
