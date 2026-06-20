from pathlib import Path

import pandas as pd


def load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(
            f"File not found: {path}. "
            f"Make sure the dataset is placed in the correct local folder."
        )

    return pd.read_csv(path)


def load_sensor_readings(path: Path) -> pd.DataFrame:
    df = load_csv(path)

    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"])

    return df


def load_machine_metadata(path: Path) -> pd.DataFrame:
    return load_csv(path)


def load_maintenance_events(path: Path) -> pd.DataFrame:
    df = load_csv(path)

    for column in ["start_timestamp", "end_timestamp"]:
        if column in df.columns:
            df[column] = pd.to_datetime(df[column])

    return df