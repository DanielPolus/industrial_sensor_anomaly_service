import json

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)
from sklearn.preprocessing import LabelEncoder

from app.core.config import (
    PROCESSED_SENSOR_DATA_PATH,
    REPORTS_DIR,
    ML_DIR,
    MODEL_PATH,
    FEATURE_COLUMNS_PATH,
    MODEL_METRICS_PATH,
)


TARGET_COLUMN = "status"


COLUMNS_TO_EXCLUDE = [
    "timestamp",
    "machine_id",

    "machine_type",
    "location",
    "anomaly_type",

    "status",
    "is_anomaly",
    "maintenance_required",
    "risk_score",

    "split",
]


def load_feature_dataset() -> pd.DataFrame:
    if not PROCESSED_SENSOR_DATA_PATH.exists():
        raise FileNotFoundError(
            f"Processed dataset not found: {PROCESSED_SENSOR_DATA_PATH}. "
            f"Run: python -m scripts.build_features"
        )

    return pd.read_csv(PROCESSED_SENSOR_DATA_PATH)


def get_feature_columns(df: pd.DataFrame) -> list[str]:
    feature_columns = [
        column
        for column in df.columns
        if column not in COLUMNS_TO_EXCLUDE
    ]

    numeric_feature_columns = [
        column
        for column in feature_columns
        if pd.api.types.is_numeric_dtype(df[column])
    ]

    return numeric_feature_columns


def main() -> None:
    print("Loading feature dataset...")

    df = load_feature_dataset()

    print("Preparing train/validation/test split...")

    train_df = df[df["split"] == "train"].copy()
    validation_df = df[df["split"] == "validation"].copy()
    test_df = df[df["split"] == "test"].copy()

    feature_columns = get_feature_columns(df)

    X_train = train_df[feature_columns]
    y_train = train_df[TARGET_COLUMN]

    X_validation = validation_df[feature_columns]
    y_validation = validation_df[TARGET_COLUMN]

    X_test = test_df[feature_columns]
    y_test = test_df[TARGET_COLUMN]

    print(f"Train rows: {len(X_train):,}")
    print(f"Validation rows: {len(X_validation):,}")
    print(f"Test rows: {len(X_test):,}")
    print(f"Features: {len(feature_columns)}")

    print("\nTraining RandomForestClassifier...")

    label_encoder = LabelEncoder()
    y_train_encoded = label_encoder.fit_transform(y_train)
    y_validation_encoded = label_encoder.transform(y_validation)
    y_test_encoded = label_encoder.transform(y_test)

    model = RandomForestClassifier(
        n_estimators=120,
        max_depth=14,
        min_samples_leaf=3,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1,
    )

    model.fit(X_train, y_train_encoded)

    print("Evaluating model...")

    validation_predictions = model.predict(X_validation)
    test_predictions = model.predict(X_test)

    validation_accuracy = accuracy_score(
        y_validation_encoded,
        validation_predictions,
    )
    test_accuracy = accuracy_score(
        y_test_encoded,
        test_predictions,
    )

    target_names = label_encoder.classes_.tolist()

    validation_report = classification_report(
        y_validation_encoded,
        validation_predictions,
        target_names=target_names,
        output_dict=True,
        zero_division=0,
    )

    test_report = classification_report(
        y_test_encoded,
        test_predictions,
        target_names=target_names,
        output_dict=True,
        zero_division=0,
    )

    test_confusion_matrix = confusion_matrix(
        y_test_encoded,
        test_predictions,
    ).tolist()

    feature_importance = (
        pd.DataFrame(
            {
                "feature": feature_columns,
                "importance": model.feature_importances_,
            }
        )
        .sort_values("importance", ascending=False)
        .head(20)
        .to_dict(orient="records")
    )

    metrics = {
        "model": "RandomForestClassifier",
        "target": TARGET_COLUMN,
        "classes": target_names,
        "rows": {
            "train": len(train_df),
            "validation": len(validation_df),
            "test": len(test_df),
        },
        "features_count": len(feature_columns),
        "validation_accuracy": validation_accuracy,
        "test_accuracy": test_accuracy,
        "validation_classification_report": validation_report,
        "test_classification_report": test_report,
        "test_confusion_matrix": test_confusion_matrix,
        "top_20_feature_importance": feature_importance,
    }

    print("\nValidation accuracy:", round(validation_accuracy, 4))
    print("Test accuracy:", round(test_accuracy, 4))

    print("\nTest classification report:")
    print(
        classification_report(
            y_test_encoded,
            test_predictions,
            target_names=target_names,
            zero_division=0,
        )
    )

    print("\nTop 10 important features:")
    for item in feature_importance[:10]:
        print(f"{item['feature']}: {item['importance']:.4f}")

    print("\nSaving model artifacts...")

    ML_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    model_artifact = {
        "model": model,
        "label_encoder": label_encoder,
    }

    joblib.dump(model_artifact, MODEL_PATH)

    with open(FEATURE_COLUMNS_PATH, "w", encoding="utf-8") as file:
        json.dump(feature_columns, file, indent=2)

    with open(MODEL_METRICS_PATH, "w", encoding="utf-8") as file:
        json.dump(metrics, file, indent=2)

    print("\nModel training completed successfully.")
    print(f"Model path: {MODEL_PATH}")
    print(f"Feature columns path: {FEATURE_COLUMNS_PATH}")
    print(f"Metrics path: {MODEL_METRICS_PATH}")


if __name__ == "__main__":
    main()
