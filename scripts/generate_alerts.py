import pandas as pd

from app.core.config import PROCESSED_SENSOR_DATA_PATH, REPORTS_DIR
from app.services.alert_service import generate_alerts


ALERTS_OUTPUT_PATH = REPORTS_DIR / "alerts.csv"


def main() -> None:
    print("Loading feature dataset...")

    if not PROCESSED_SENSOR_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {PROCESSED_SENSOR_DATA_PATH}. "
            f"Run: python -m scripts.build_features"
        )

    feature_df = pd.read_csv(PROCESSED_SENSOR_DATA_PATH)
    feature_df["timestamp"] = pd.to_datetime(feature_df["timestamp"])

    print("Generating rule-based alerts...")

    alerts_df = generate_alerts(feature_df)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    alerts_df.to_csv(ALERTS_OUTPUT_PATH, index=False)

    print("\nAlerts generated successfully.")
    print(f"Output path: {ALERTS_OUTPUT_PATH}")
    print(f"Total alerts: {len(alerts_df):,}")

    if alerts_df.empty:
        print("No alerts generated.")
        return

    print("\nSeverity distribution:")
    print(alerts_df["severity"].value_counts())

    print("\nAlert type distribution:")
    print(alerts_df["alert_type"].value_counts())

    print("\nSample alerts:")
    print(alerts_df.head(10))


if __name__ == "__main__":
    main()