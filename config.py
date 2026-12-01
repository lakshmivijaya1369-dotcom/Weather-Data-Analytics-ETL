"""Shared project configuration."""
from pathlib import Path
import os
from datetime import date, timedelta
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)
load_dotenv(ROOT_DIR / ".env")

CITIES = [
    {"city": "Chennai", "latitude": 13.0827, "longitude": 80.2707},
    {"city": "Hyderabad", "latitude": 17.3850, "longitude": 78.4867},
    {"city": "Bengaluru", "latitude": 12.9716, "longitude": 77.5946},
    {"city": "Mumbai", "latitude": 19.0760, "longitude": 72.8777},
    {"city": "Delhi", "latitude": 28.6139, "longitude": 77.2090},
]

API_URL = "https://archive-api.open-meteo.com/v1/archive"
HOURLY_VARIABLES = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
]

def get_date_range():
    """Use explicit .env dates or the last seven completed calendar days."""
    start = os.getenv("START_DATE", "").strip()
    end = os.getenv("END_DATE", "").strip()
    if start and end:
        return start, end
    yesterday = date.today() - timedelta(days=1)
    end_date = yesterday - timedelta(days=1)  # leave one day for archive publication lag
    start_date = end_date - timedelta(days=6)
    return start_date.isoformat(), end_date.isoformat()

def mysql_url():
    """Build a SQLAlchemy URL while safely escaping special password characters."""
    from sqlalchemy import URL
    return URL.create(
        "mysql+pymysql",
        username=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        database=os.getenv("DB_NAME", "weather_analytics"),
        query={"charset": "utf8mb4"},
    )
