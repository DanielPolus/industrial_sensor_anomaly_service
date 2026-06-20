import pandas as pd


SENSOR_COLUMNS = [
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
]


def add_time_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    df["is_weekend"] = df["day_of_week"].isin([5, 6]).astype(int)

    return df


def add_delta_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_values(["machine_id", "timestamp"])

    for column in SENSOR_COLUMNS:
        df[f"{column}_delta"] = (
            df.groupby("machine_id")[column]
            .diff()
            .fillna(0)
        )

    return df


def add_rolling_features(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = df.sort_values(["machine_id", "timestamp"])

    rolling_windows = {
        "1h": 6,
        "3h": 18,
    }

    for column in [
        "temperature_c",
        "vibration_mm_s",
        "pressure_bar",
        "current_a",
        "rpm",
        "power_kw",
        "load_pct",
    ]:
        grouped = df.groupby("machine_id")[column]

        for window_name, window_size in rolling_windows.items():
            df[f"{column}_rolling_mean_{window_name}"] = (
                grouped.transform(
                    lambda series: series.rolling(
                        window=window_size,
                        min_periods=1,
                    ).mean()
                )
            )

            df[f"{column}_rolling_std_{window_name}"] = (
                grouped.transform(
                    lambda series: series.rolling(
                        window=window_size,
                        min_periods=1,
                    ).std()
                ).fillna(0)
            )

            df[f"{column}_rolling_max_{window_name}"] = (
                grouped.transform(
                    lambda series: series.rolling(
                        window=window_size,
                        min_periods=1,
                    ).max()
                )
            )

            df[f"{column}_rolling_min_{window_name}"] = (
                grouped.transform(
                    lambda series: series.rolling(
                        window=window_size,
                        min_periods=1,
                    ).min()
                )
            )

    return df


def add_baseline_deviation_features(
    sensor_df: pd.DataFrame,
    metadata_df: pd.DataFrame,
) -> pd.DataFrame:
    df = sensor_df.copy()

    baseline_columns = [
        "machine_id",
        "age_years",
        "normal_temperature_c",
        "normal_vibration_mm_s",
        "normal_pressure_bar",
        "normal_current_a",
        "normal_rpm",
    ]

    df = df.merge(
        metadata_df[baseline_columns],
        on="machine_id",
        how="left",
    )

    df["temperature_deviation_from_baseline"] = (
        df["temperature_c"] - df["normal_temperature_c"]
    )

    df["vibration_deviation_from_baseline"] = (
        df["vibration_mm_s"] - df["normal_vibration_mm_s"]
    )

    df["pressure_deviation_from_baseline"] = (
        df["pressure_bar"] - df["normal_pressure_bar"]
    )

    df["current_deviation_from_baseline"] = (
        df["current_a"] - df["normal_current_a"]
    )

    df["rpm_deviation_from_baseline"] = (
        df["rpm"] - df["normal_rpm"]
    )

    return df


def build_feature_dataset(
    sensor_df: pd.DataFrame,
    metadata_df: pd.DataFrame,
) -> pd.DataFrame:
    df = sensor_df.copy()

    df = add_time_features(df)
    df = add_delta_features(df)
    df = add_rolling_features(df)
    df = add_baseline_deviation_features(df, metadata_df)

    df = df.sort_values(["timestamp", "machine_id"]).reset_index(drop=True)

    return df