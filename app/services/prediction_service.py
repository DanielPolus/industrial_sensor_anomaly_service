import json
from functools import lru_cache

import joblib
import pandas as pd

from app.core.config import (
    MODEL_PATH,
    FEATURE_COLUMNS_PATH,
    MACHINE_METADATA_PATH,
)
from app.schemas.prediction import SensorPredictionRequest


SENSOR_INPUT_COLUMNS = [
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


@lru_cache(maxsize=1)
def load_model_artifact() -> dict:
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model file not found: {MODEL_PATH}. "
            f"Run: python -m scripts.train_model"
        )

    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def load_feature_columns() -> list[str]:
    if not FEATURE_COLUMNS_PATH.exists():
        raise FileNotFoundError(
            f"Feature columns file not found: {FEATURE_COLUMNS_PATH}. "
            f"Run: python -m scripts.train_model"
        )

    with open(FEATURE_COLUMNS_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


@lru_cache(maxsize=1)
def load_machine_metadata() -> pd.DataFrame:
    if not MACHINE_METADATA_PATH.exists():
        raise FileNotFoundError(
            f"Machine metadata file not found: {MACHINE_METADATA_PATH}."
        )

    return pd.read_csv(MACHINE_METADATA_PATH)


def get_machine_metadata(machine_id: str) -> dict:
    metadata_df = load_machine_metadata()

    machine_rows = metadata_df[metadata_df["machine_id"] == machine_id]

    if machine_rows.empty:
        raise ValueError(f"Unknown machine_id: {machine_id}")

    return machine_rows.iloc[0].to_dict()


def add_direct_sensor_features(
    row: dict,
    request_data: dict,
) -> dict:
    for column in SENSOR_INPUT_COLUMNS:
        row[column] = request_data[column]

    return row


def add_baseline_features(
    row: dict,
    request_data: dict,
    machine_metadata: dict,
) -> dict:
    row["age_years"] = machine_metadata["age_years"]

    row["normal_temperature_c"] = machine_metadata["normal_temperature_c"]
    row["normal_vibration_mm_s"] = machine_metadata["normal_vibration_mm_s"]
    row["normal_pressure_bar"] = machine_metadata["normal_pressure_bar"]
    row["normal_current_a"] = machine_metadata["normal_current_a"]
    row["normal_rpm"] = machine_metadata["normal_rpm"]

    row["temperature_deviation_from_baseline"] = (
        request_data["temperature_c"] - machine_metadata["normal_temperature_c"]
    )

    row["vibration_deviation_from_baseline"] = (
        request_data["vibration_mm_s"] - machine_metadata["normal_vibration_mm_s"]
    )

    row["pressure_deviation_from_baseline"] = (
        request_data["pressure_bar"] - machine_metadata["normal_pressure_bar"]
    )

    row["current_deviation_from_baseline"] = (
        request_data["current_a"] - machine_metadata["normal_current_a"]
    )

    row["rpm_deviation_from_baseline"] = (
        request_data["rpm"] - machine_metadata["normal_rpm"]
    )

    return row


def add_time_features(row: dict) -> dict:
    row["hour"] = 0
    row["day_of_week"] = 0
    row["is_weekend"] = 0

    return row


def add_delta_features(row: dict) -> dict:
    for column in SENSOR_INPUT_COLUMNS:
        row[f"{column}_delta"] = 0

    return row


def add_single_point_rolling_features(
    row: dict,
    request_data: dict,
) -> dict:
    rolling_base_columns = [
        "temperature_c",
        "vibration_mm_s",
        "pressure_bar",
        "current_a",
        "rpm",
        "power_kw",
        "load_pct",
    ]

    windows = ["1h", "3h"]

    for column in rolling_base_columns:
        current_value = request_data[column]

        for window in windows:
            row[f"{column}_rolling_mean_{window}"] = current_value
            row[f"{column}_rolling_std_{window}"] = 0
            row[f"{column}_rolling_max_{window}"] = current_value
            row[f"{column}_rolling_min_{window}"] = current_value

    return row


def build_single_prediction_features(
    request: SensorPredictionRequest,
) -> pd.DataFrame:
    request_data = request.model_dump()
    machine_metadata = get_machine_metadata(request.machine_id)

    feature_columns = load_feature_columns()

    row = {column: 0 for column in feature_columns}

    row = add_direct_sensor_features(row, request_data)
    row = add_baseline_features(row, request_data, machine_metadata)
    row = add_time_features(row)
    row = add_delta_features(row)
    row = add_single_point_rolling_features(row, request_data)

    return pd.DataFrame([row], columns=feature_columns)


def predict_status(request: SensorPredictionRequest) -> dict:
    model_artifact = load_model_artifact()
    model = model_artifact["model"]
    label_encoder = model_artifact["label_encoder"]

    features = build_single_prediction_features(request)

    prediction_encoded = model.predict(features)[0]
    probabilities = model.predict_proba(features)[0]

    predicted_status = label_encoder.inverse_transform([prediction_encoded])[0]

    class_probabilities = {
        class_name: round(float(probability), 4)
        for class_name, probability in zip(label_encoder.classes_, probabilities)
    }

    confidence = max(class_probabilities.values())
    is_anomaly = predicted_status in {"warning", "critical"}

    if predicted_status == "critical":
        message = (
            "Critical equipment condition detected. "
            "Immediate inspection is recommended."
        )
    elif predicted_status == "warning":
        message = (
            "Warning condition detected. "
            "Preventive maintenance should be considered."
        )
    else:
        message = "Machine condition appears normal."

    return {
        "machine_id": request.machine_id,
        "predicted_status": predicted_status,
        "confidence": confidence,
        "class_probabilities": class_probabilities,
        "is_anomaly": is_anomaly,
        "message": message,
    }