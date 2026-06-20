import pandas as pd


REQUIRED_SENSOR_COLUMNS = {
    "timestamp",
    "machine_id",
    "machine_type",
    "location",
    "temperature_c",
    "vibration_mm_s",
    "pressure_bar",
    "current_a",
    "rpm",
    "voltage_v",
    "power_kw",
    "ambient_temp_c",
    "humidity_pct",
    "load_pct",
    "risk_score",
    "status",
    "is_anomaly",
    "anomaly_type",
    "maintenance_required",
    "split",
}


REQUIRED_METADATA_COLUMNS = {
    "machine_id",
    "machine_type",
    "location",
    "installation_year",
    "age_years",
    "normal_temperature_c",
    "normal_vibration_mm_s",
    "normal_pressure_bar",
    "normal_current_a",
    "normal_rpm",
}


REQUIRED_EVENTS_COLUMNS = {
    "event_id",
    "machine_id",
    "start_timestamp",
    "end_timestamp",
    "duration_minutes",
    "anomaly_type",
    "severity",
    "maintenance_required",
}


def check_required_columns(
    df: pd.DataFrame,
    required_columns: set[str],
    dataset_name: str,
) -> None:
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"{dataset_name} is missing required columns: "
            f"{sorted(missing_columns)}"
        )


def check_duplicates(df: pd.DataFrame, subset: list[str], dataset_name: str) -> int:
    duplicated_count = df.duplicated(subset=subset).sum()

    if duplicated_count > 0:
        print(
            f"Warning: {dataset_name} has {duplicated_count} duplicated rows "
            f"by columns {subset}."
        )

    return duplicated_count


def check_missing_values(df: pd.DataFrame, dataset_name: str) -> pd.Series:
    missing = df.isna().sum()
    missing = missing[missing > 0]

    if not missing.empty:
        print(f"Warning: {dataset_name} has missing values:")
        print(missing)

    return missing


def validate_sensor_readings(df: pd.DataFrame) -> None:
    check_required_columns(df, REQUIRED_SENSOR_COLUMNS, "sensor_readings")

    check_duplicates(
        df=df,
        subset=["timestamp", "machine_id"],
        dataset_name="sensor_readings",
    )

    check_missing_values(df, "sensor_readings")

    allowed_statuses = {"normal", "warning", "critical"}
    actual_statuses = set(df["status"].unique())

    unknown_statuses = actual_statuses - allowed_statuses
    if unknown_statuses:
        raise ValueError(f"Unknown status values found: {unknown_statuses}")

    if df["timestamp"].isna().any():
        raise ValueError("Some timestamp values could not be parsed.")


def validate_machine_metadata(df: pd.DataFrame) -> None:
    check_required_columns(df, REQUIRED_METADATA_COLUMNS, "machine_metadata")

    check_duplicates(
        df=df,
        subset=["machine_id"],
        dataset_name="machine_metadata",
    )

    check_missing_values(df, "machine_metadata")


def validate_maintenance_events(df: pd.DataFrame) -> None:
    check_required_columns(df, REQUIRED_EVENTS_COLUMNS, "maintenance_events")

    check_duplicates(
        df=df,
        subset=["event_id"],
        dataset_name="maintenance_events",
    )

    check_missing_values(df, "maintenance_events")