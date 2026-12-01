SELECT VERSION();

CREATE DATABASE IF NOT EXISTS weather_analytics;

SHOW DATABASES;

USE weather_analytics;
SELECT * FROM daily_weather;

SELECT COUNT(*) AS total_records
FROM daily_weather;

SELECT 
    c.city_name,
    COUNT(*) AS total_days,
    ROUND(AVG(d.avg_temperature_c), 2) AS average_temperature
FROM daily_weather d
JOIN cities c
ON d.city_id = c.city_id
GROUP BY c.city_name;

SELECT
    c.city_name,
    ROUND(AVG(d.avg_temperature_c), 2) AS avg_temp
FROM daily_weather d
JOIN cities c ON d.city_id = c.city_id
GROUP BY c.city_name
ORDER BY avg_temp DESC
LIMIT 1;

SELECT
    c.city_name,
    ROUND(SUM(d.total_precipitation_mm), 2) AS total_rainfall
FROM daily_weather d
JOIN cities c
    ON d.city_id = c.city_id
GROUP BY c.city_name
ORDER BY total_rainfall DESC;

SELECT
    c.city_name,
    MAX(d.max_wind_speed_kmh) AS highest_wind_speed
FROM daily_weather d
JOIN cities c
    ON d.city_id = c.city_id
GROUP BY c.city_name
ORDER BY highest_wind_speed DESC;

SELECT
    city_name,
    avg_temp,
    DENSE_RANK() OVER (ORDER BY avg_temp DESC) AS temperature_rank
FROM (
    SELECT
        c.city_name,
        AVG(d.avg_temperature_c) AS avg_temp
    FROM daily_weather d
    JOIN cities c
        ON d.city_id = c.city_id
    GROUP BY c.city_name
) AS city_summary;