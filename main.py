"""Run the full Extract -> Transform -> Load pipeline."""
from extraction.extract import extract_weather
from transformation.clean import transform_weather
from loading.load_mysql import load_weather

def main():
    print("=" * 65)
    print("WEATHER DATA ANALYTICS - ETL PIPELINE")
    print("=" * 65)
    extract_weather()
    print("\n[1/3] Extraction completed.")
    transform_weather()
    print("\n[2/3] Transformation completed.")
    load_weather()
    print("\n[3/3] Loading completed.")
    print("\nETL PIPELINE FINISHED SUCCESSFULLY.")

if __name__ == "__main__":
    main()
