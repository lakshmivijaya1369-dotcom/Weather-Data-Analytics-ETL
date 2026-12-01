-- Run this script in MySQL Workbench if you want to create the schema manually.
CREATE DATABASE IF NOT EXISTS weather_analytics;
USE weather_analytics;

CREATE TABLE IF NOT EXISTS cities (
    city_id INT AUTO_INCREMENT PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL UNIQUE,
    latitude DECIMAL(9,6),
    longitude DECIMAL(9,6)
);

CREATE TABLE IF NOT EXISTS daily_weather (
    weather_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    city_id INT NOT NULL,
    observation_date DATE NOT NULL,
    avg_temperature_c DECIMAL(6,2),
    avg_humidity_pct DECIMAL(6,2),
    total_precipitation_mm DECIMAL(8,2),
    max_wind_speed_kmh DECIMAL(8,2),
    CONSTRAINT fk_daily_weather_city FOREIGN KEY (city_id) REFERENCES cities(city_id),
    CONSTRAINT uq_city_observation_date UNIQUE (city_id, observation_date)
);
