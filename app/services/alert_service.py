from dataclasses import dataclass
from typing import Optional

import pandas as pd


@dataclass
class Alert:
    machine_id: str
    timestamp: str
    severity: str
    alert_type: str
    message: str
    recommended_action: str


def detect_temperature_alert(row: pd.Series) -> Optional[Alert]:
    if row["temperature_deviation_from_baseline"] >= 18:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="critical",
            alert_type="high_temperature",
            message="Temperature is critically above the normal operating baseline.",
            recommended_action="Stop or reduce machine load and inspect the cooling system immediately.",
        )

    if row["temperature_deviation_from_baseline"] >= 10:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="warning",
            alert_type="high_temperature",
            message="Temperature is above the expected operating baseline.",
            recommended_action="Check machine load, cooling system, and recent operating conditions.",
        )

    return None


def detect_vibration_alert(row: pd.Series) -> Optional[Alert]:
    if row["vibration_deviation_from_baseline"] >= 3.0:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="critical",
            alert_type="high_vibration",
            message="Vibration is critically above the normal machine baseline.",
            recommended_action="Inspect bearings, shaft alignment, and mechanical mounting immediately.",
        )

    if row["vibration_deviation_from_baseline"] >= 1.4:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="warning",
            alert_type="high_vibration",
            message="Vibration is above the expected operating baseline.",
            recommended_action="Schedule bearing and alignment inspection during the next maintenance window.",
        )

    return None


def detect_pressure_alert(row: pd.Series) -> Optional[Alert]:
    if row["pressure_deviation_from_baseline"] <= -3.0:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="critical",
            alert_type="low_pressure",
            message="Pressure is critically below the normal operating baseline.",
            recommended_action="Inspect the system for possible leakage, blockage, or pump failure.",
        )

    if row["pressure_deviation_from_baseline"] <= -1.5:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="warning",
            alert_type="low_pressure",
            message="Pressure is below the expected operating baseline.",
            recommended_action="Check pressure stability and inspect for early signs of leakage.",
        )

    return None


def detect_current_alert(row: pd.Series) -> Optional[Alert]:
    if row["current_deviation_from_baseline"] >= 12:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="critical",
            alert_type="high_current",
            message="Electrical current is critically above the normal baseline.",
            recommended_action="Reduce load and inspect the electrical system immediately.",
        )

    if row["current_deviation_from_baseline"] >= 6:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="warning",
            alert_type="high_current",
            message="Electrical current is above the expected baseline.",
            recommended_action="Check machine load, motor condition, and power consumption trend.",
        )

    return None


def detect_rpm_instability_alert(row: pd.Series) -> Optional[Alert]:
    if abs(row["rpm_deviation_from_baseline"]) >= 250:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="critical",
            alert_type="rpm_instability",
            message="RPM deviation is critically high.",
            recommended_action="Inspect drive system, motor control, and mechanical load immediately.",
        )

    if abs(row["rpm_deviation_from_baseline"]) >= 140:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="warning",
            alert_type="rpm_instability",
            message="RPM deviation is higher than expected.",
            recommended_action="Check motor control settings and load variation.",
        )

    return None


def detect_risk_score_alert(row: pd.Series) -> Optional[Alert]:
    if row["risk_score"] >= 0.8:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="critical",
            alert_type="high_risk_score",
            message="Overall risk score indicates critical equipment condition.",
            recommended_action="Review all sensor readings and perform immediate technical inspection.",
        )

    if row["risk_score"] >= 0.5:
        return Alert(
            machine_id=row["machine_id"],
            timestamp=str(row["timestamp"]),
            severity="warning",
            alert_type="elevated_risk_score",
            message="Overall risk score is elevated.",
            recommended_action="Monitor machine closely and plan preventive maintenance if trend continues.",
        )

    return None


def detect_alerts_for_row(row: pd.Series) -> list[Alert]:
    alert_checks = [
        detect_temperature_alert,
        detect_vibration_alert,
        detect_pressure_alert,
        detect_current_alert,
        detect_rpm_instability_alert,
        detect_risk_score_alert,
    ]

    alerts = []

    for check in alert_checks:
        alert = check(row)
        if alert is not None:
            alerts.append(alert)

    return alerts


def generate_alerts(df: pd.DataFrame) -> pd.DataFrame:
    alerts: list[dict] = []

    for _, row in df.iterrows():
        row_alerts = detect_alerts_for_row(row)

        for alert in row_alerts:
            alerts.append(
                {
                    "machine_id": alert.machine_id,
                    "timestamp": alert.timestamp,
                    "severity": alert.severity,
                    "alert_type": alert.alert_type,
                    "message": alert.message,
                    "recommended_action": alert.recommended_action,
                }
            )

    return pd.DataFrame(alerts)