# Weather Data Analytics Using an ETL Pipeline

A beginner-friendly Data Engineering project that extracts historical weather data from the Open-Meteo Archive API, cleans and standardizes it with Python/Pandas, loads it into MySQL, and answers business questions with SQL.

## 1. Business problem

Organizations planning outdoor activities, logistics, agriculture-related operations, or city services may need to compare weather conditions across locations. Raw API data is not always ready for analysis: it can contain missing values, duplicate records, inconsistent city labels, and invalid measurements.

This pipeline creates a repeatable process to collect, validate, clean, store, and analyze weather observations for five Indian cities.

## 2. Pipeline

1. **Extract:** `extraction/extract.py` calls the Open-Meteo Historical Weather API for Chennai, Hyderabad, Bengaluru, Mumbai, and Delhi. It saves the raw JSON and raw hourly CSV.
2. **Transform:** `transformation/clean.py` standardizes city names and timestamps, removes duplicate observations, validates measurement ranges, handles short gaps by interpolation, and aggregates hourly observations into daily records.
3. **Load:** `loading/load_mysql.py` creates the MySQL database/tables and upserts city and daily-weather records.
4. **Analyze:** `sql/business_queries.sql` contains business queries using `JOIN`, `GROUP BY`, aggregate functions, subqueries, and window functions.

## 3. Data source

- API: Open-Meteo Historical Weather API (Archive API)
- Documentation: https://open-meteo.com/en/docs/historical-weather-api
- Endpoint: `https://archive-api.open-meteo.com/v1/archive`
- No API key is normally required for this educational use.
- The script requests hourly temperature, relative humidity, precipitation, and wind speed. It aggregates these into daily metrics.

The default date range is the last seven completed days. You can set `START_DATE` and `END_DATE` in `.env`. Historical API availability can lag, so if the most recent dates are unavailable, choose an older date range.

## 4. Requirements

- Windows/macOS/Linux
- Python 3.10 or newer
- MySQL Server 8.x (or compatible MySQL server)
- VS Code recommended
- Internet connection for API extraction

## 5. Setup (Windows PowerShell)

Open this project folder in VS Code. In the VS Code terminal, run:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and enter your MySQL password. Make sure MySQL Server is running.

If PowerShell blocks activation, run this once in the current terminal:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## 6. Run the complete pipeline

```powershell
python main.py
```

The program performs extraction, transformation, and loading in sequence. It creates:
- `data/raw_weather.json`
- `data/raw_weather.csv`
- `data/cleaned_daily_weather.csv`

It then loads the cleaned daily records into MySQL database `weather_analytics`.

You can also run each stage separately:

```powershell
python -m extraction.extract
python -m transformation.clean
python -m loading.load_mysql
```

## 7. Verify the database

Open MySQL Workbench or the MySQL command line and run:

```sql
USE weather_analytics;
SHOW TABLES;
SELECT * FROM cities;
SELECT * FROM daily_weather ORDER BY observation_date, city_id;
```

Then open `sql/business_queries.sql` and execute the queries one by one.

## 8. Tables

### `cities`
- `city_id`: primary key
- `city_name`: unique city name
- `latitude`, `longitude`: coordinates

### `daily_weather`
- `weather_id`: primary key
- `city_id`: foreign key to `cities`
- `observation_date`: date of observation
- `avg_temperature_c`: daily mean temperature in Celsius
- `avg_humidity_pct`: daily mean relative humidity percentage
- `total_precipitation_mm`: daily precipitation sum in millimetres
- `max_wind_speed_kmh`: daily maximum wind speed in km/h
- Unique key: (`city_id`, `observation_date`), which prevents duplicate daily rows.

## 9. Data quality rules

- City names are trimmed and standardized.
- Timestamps are parsed into a consistent datetime format.
- Duplicate city/timestamp rows are removed.
- Temperature is accepted only in the range -90°C to 60°C.
- Relative humidity is accepted only in the range 0% to 100%.
- Precipitation and wind speed cannot be negative.
- Invalid measurements are changed to missing values.
- Short gaps of up to two consecutive hourly records are interpolated within each city. Remaining missing measurements are ignored by daily aggregation.
- Rows without a valid timestamp or city are removed.
- Daily values are calculated as mean temperature, mean humidity, sum of precipitation, and maximum wind speed.

These are project validation rules, not a claim that every unusual weather event is impossible. Explain the rules and their limitations in the viva.

## 10. Project execution results

The ETL pipeline executed successfully using the Open-Meteo Historical Weather API.

### Processing summary

| Metric | Result |
|---|---:|
| Cities processed | 5 |
| Hourly records extracted | 840 |
| Daily records generated | 35 |
| Date range | 7 days |
| Duplicate hourly records removed | 0 |
| Database | MySQL (`weather_analytics`) |

### Key business findings

- Mumbai recorded the highest average temperature at approximately 28.16°C.
- Delhi recorded the lowest average temperature at approximately 18.40°C.
- SQL window functions were used to rank cities by average temperature.

These results demonstrate how raw weather data can be transformed into structured information for business analysis.

## 11. Important notes

- This is a historical-data project, not a live weather alert system.
- API data availability and coverage can vary by location and date.
- The sample output is created only after you run the pipeline; no fake API result is included in the project.
- Do not upload your `.env` file or share your database password.
- For a fresh rerun, the loader updates existing city/date records rather than creating duplicate daily rows.

## 12. Suggested submission evidence

Capture screenshots of:
1. Successful API extraction and the raw CSV.
2. Cleaning log and cleaned daily CSV.
3. MySQL `cities` and `daily_weather` tables.
4. At least five business SQL query results.
5. The project folder and successful `python main.py` run.

## 13. Five-minute explanation outline

- 0:00–0:40 — Introduce the business problem and objective.
- 0:40–1:30 — Explain the API and extraction.
- 1:30–3:00 — Explain cleaning, validation, standardization, and aggregation.
- 3:00–3:40 — Explain MySQL tables, primary key, foreign key, and loading.
- 3:40–4:40 — Demonstrate business queries and insights.
- 4:40–5:00 — Summarize what the pipeline achieves and its limitations.
