from app.core.config import (
    SENSOR_READINGS_PATH,
    MACHINE_METADATA_PATH,
    MAINTENANCE_EVENTS_PATH,
)
from app.services.data_loader import (
    load_sensor_readings,
    load_machine_metadata,
    load_maintenance_events,
)
from app.services.data_validation import (
    validate_sensor_readings,
    validate_machine_metadata,
    validate_maintenance_events,
)


def main() -> None:
    print("Loading datasets...")

    sensor_df = load_sensor_readings(SENSOR_READINGS_PATH)
    metadata_df = load_machine_metadata(MACHINE_METADATA_PATH)
    events_df = load_maintenance_events(MAINTENANCE_EVENTS_PATH)

    print("Validating datasets...")

    validate_sensor_readings(sensor_df)
    validate_machine_metadata(metadata_df)
    validate_maintenance_events(events_df)

    print("\nDatasets loaded and validated successfully.")

    print("\nSensor readings:")
    print(f"Rows: {len(sensor_df):,}")
    print(f"Machines: {sensor_df['machine_id'].nunique()}")
    print(f"Period: {sensor_df['timestamp'].min()} — {sensor_df['timestamp'].max()}")

    print("\nStatus distribution:")
    print(sensor_df["status"].value_counts())

    print("\nAnomaly type distribution:")
    print(sensor_df["anomaly_type"].value_counts())

    print("\nMachine metadata:")
    print(f"Rows: {len(metadata_df):,}")

    print("\nMaintenance events:")
    print(f"Rows: {len(events_df):,}")


if __name__ == "__main__":
    main()