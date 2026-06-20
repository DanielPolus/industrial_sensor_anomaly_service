from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
ML_DIR = BASE_DIR / "app" / "ml"

RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
REPORTS_DIR = DATA_DIR / "reports"

SENSOR_READINGS_PATH = RAW_DATA_DIR / "sensor_readings.csv"
MACHINE_METADATA_PATH = RAW_DATA_DIR / "machine_metadata.csv"
MAINTENANCE_EVENTS_PATH = RAW_DATA_DIR / "maintenance_events.csv"
PROCESSED_SENSOR_DATA_PATH = PROCESSED_DATA_DIR / "sensor_features.csv"

MODEL_PATH = MODELS_DIR / "machine_status_model.joblib"
FEATURE_COLUMNS_PATH = MODELS_DIR / "feature_columns.json"
MODEL_METRICS_PATH = REPORTS_DIR / "model_metrics.json"


class Settings(BaseSettings):
    app_name: str = "Industrial Sensor Anomaly Detection Service"
    app_version: str = "0.1.0"

    database_url: str = "sqlite:///./industrial_monitoring.db"
    cors_origins: str = (
        "http://localhost:3000,"
        "http://127.0.0.1:3000,"
        "http://localhost:5173,"
        "http://127.0.0.1:5173"
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
    )

    @property
    def cors_origin_list(self) -> list[str]:
        return [
            origin.strip()
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]


settings = Settings()
