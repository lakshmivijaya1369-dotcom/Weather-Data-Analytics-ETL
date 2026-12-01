"""Load daily weather records into MySQL using SQLAlchemy."""
import sys
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text
from sqlalchemy.dialects.mysql import insert

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from config import DATA_DIR, mysql_url

def create_database_if_missing():
    """Create the configured database before connecting to it."""
    from sqlalchemy import URL
    import os
    server_url = URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        query={"charset": "utf8mb4"},
    )
    database_name = os.getenv("DB_NAME", "weather_analytics")
    server_engine = create_engine(server_url)
    with server_engine.begin() as connection:
        safe_name = database_name.replace("`", "")
        connection.execute(text(f"CREATE DATABASE IF NOT EXISTS `{safe_name}` CHARACTER SET utf8mb4"))
    server_engine.dispose()

def load_weather(input_path=None):
    input_path = Path(input_path) if input_path else DATA_DIR / "cleaned_daily_weather.csv"
    if not input_path.exists():
        raise FileNotFoundError(f"Cleaned file not found: {input_path}. Run transformation first.")

    df = pd.read_csv(input_path, parse_dates=["observation_date"])
    if df.empty:
        raise ValueError("Cleaned file contains no rows.")

    create_database_if_missing()
    engine = create_engine(mysql_url(), pool_pre_ping=True)

    try:
        with engine.begin() as connection:
            connection.execute(text("""
                CREATE TABLE IF NOT EXISTS cities (
                    city_id INT AUTO_INCREMENT PRIMARY KEY,
                    city_name VARCHAR(100) NOT NULL UNIQUE,
                    latitude DECIMAL(9,6) NULL,
                    longitude DECIMAL(9,6) NULL
                ) ENGINE=InnoDB
            """))
            connection.execute(text("""
                CREATE TABLE IF NOT EXISTS daily_weather (
                    weather_id BIGINT AUTO_INCREMENT PRIMARY KEY,
                    city_id INT NOT NULL,
                    observation_date DATE NOT NULL,
                    avg_temperature_c DECIMAL(6,2) NULL,
                    avg_humidity_pct DECIMAL(6,2) NULL,
                    total_precipitation_mm DECIMAL(8,2) NULL,
                    max_wind_speed_kmh DECIMAL(8,2) NULL,
                    CONSTRAINT fk_daily_weather_city
                        FOREIGN KEY (city_id) REFERENCES cities(city_id),
                    CONSTRAINT uq_city_observation_date
                        UNIQUE (city_id, observation_date)
                ) ENGINE=InnoDB
            """))

            city_coordinates = {
                "Chennai": (13.0827, 80.2707),
                "Hyderabad": (17.3850, 78.4867),
                "Bengaluru": (12.9716, 77.5946),
                "Mumbai": (19.0760, 72.8777),
                "Delhi": (28.6139, 77.2090),
            }
            for city_name in sorted(df["city"].dropna().unique()):
                latitude, longitude = city_coordinates.get(city_name, (None, None))
                connection.execute(
                    text("""
                        INSERT INTO cities (city_name, latitude, longitude)
                        VALUES (:name, :lat, :lon)
                        ON DUPLICATE KEY UPDATE
                            latitude = VALUES(latitude),
                            longitude = VALUES(longitude)
                    """),
                    {"name": city_name, "lat": latitude, "lon": longitude},
                )

            city_rows = connection.execute(text("SELECT city_id, city_name FROM cities")).mappings()
            city_ids = {row["city_name"]: row["city_id"] for row in city_rows}

            records = []
            for row in df.to_dict(orient="records"):
                records.append({
                    "city_id": city_ids[row["city"]],
                    "observation_date": pd.Timestamp(row["observation_date"]).date(),
                    "avg_temperature_c": None if pd.isna(row["avg_temperature_c"]) else float(row["avg_temperature_c"]),
                    "avg_humidity_pct": None if pd.isna(row["avg_humidity_pct"]) else float(row["avg_humidity_pct"]),
                    "total_precipitation_mm": None if pd.isna(row["total_precipitation_mm"]) else float(row["total_precipitation_mm"]),
                    "max_wind_speed_kmh": None if pd.isna(row["max_wind_speed_kmh"]) else float(row["max_wind_speed_kmh"]),
                })

            statement = text("""
                INSERT INTO daily_weather
                    (city_id, observation_date, avg_temperature_c, avg_humidity_pct,
                     total_precipitation_mm, max_wind_speed_kmh)
                VALUES
                    (:city_id, :observation_date, :avg_temperature_c, :avg_humidity_pct,
                     :total_precipitation_mm, :max_wind_speed_kmh)
                ON DUPLICATE KEY UPDATE
                    avg_temperature_c = VALUES(avg_temperature_c),
                    avg_humidity_pct = VALUES(avg_humidity_pct),
                    total_precipitation_mm = VALUES(total_precipitation_mm),
                    max_wind_speed_kmh = VALUES(max_wind_speed_kmh)
            """)
            connection.execute(statement, records)

            total = connection.execute(text("SELECT COUNT(*) FROM daily_weather")).scalar_one()
            print(f"Loaded/updated {len(records)} daily records.")
            print(f"Total daily_weather rows currently in database: {total}")
    finally:
        engine.dispose()

if __name__ == "__main__":
    load_weather()
