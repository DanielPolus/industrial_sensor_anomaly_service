from app.core.config import (
    SENSOR_READINGS_PATH,
    MACHINE_METADATA_PATH,
    PROCESSED_DATA_DIR,
    PROCESSED_SENSOR_DATA_PATH,
)
from app.services.data_loader import (
    load_sensor_readings,
    load_machine_metadata,
)
from app.services.data_validation import (
    validate_sensor_readings,
    validate_machine_metadata,
)
from app.services.feature_engineering import build_feature_dataset


def main() -> None:
    print("Loading raw datasets...")

    sensor_df = load_sensor_readings(SENSOR_READINGS_PATH)
    metadata_df = load_machine_metadata(MACHINE_METADATA_PATH)

    print("Validating raw datasets...")

    validate_sensor_readings(sensor_df)
    validate_machine_metadata(metadata_df)

    print("Building feature dataset...")

    feature_df = build_feature_dataset(
        sensor_df=sensor_df,
        metadata_df=metadata_df,
    )

    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    feature_df.to_csv(PROCESSED_SENSOR_DATA_PATH, index=False)

    print("\nFeature dataset created successfully.")
    print(f"Output path: {PROCESSED_SENSOR_DATA_PATH}")
    print(f"Rows: {len(feature_df):,}")
    print(f"Columns: {len(feature_df.columns)}")

    print("\nFirst columns:")
    print(feature_df.columns[:20].to_list())

    print("\nLast columns:")
    print(feature_df.columns[-20:].to_list())


if __name__ == "__main__":
    main()
