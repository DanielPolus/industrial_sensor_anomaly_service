# Industrial Sensor Anomaly Service

FastAPI backend service for monitoring industrial equipment sensor data, running ML-based machine status predictions, and creating maintenance alerts.

This repository is a sanitized public version of a **paid freelance client project**. The original work was delivered for a company request, while client-specific datasets, generated feature files, trained model artifacts, and local database files are not included in this public repository for confidentiality and size reasons.

## Project Overview

The service receives industrial sensor readings, predicts the current machine condition, stores prediction history, and creates maintenance alerts when the predicted status requires attention.

The backend is built around a practical maintenance-monitoring workflow:

1. receive sensor data from industrial equipment;
2. validate and store the reading;
3. run a trained ML model for status prediction;
4. save the prediction result and probabilities;
5. create an alert for `warning` or `critical` states;
6. provide history and dashboard endpoints for further monitoring.

## Main Features

- Machine status prediction: `normal`, `warning`, `critical`
- Sensor reading ingestion and storage
- Prediction history
- Maintenance alert creation
- Alert resolving workflow
- Dashboard summary endpoint
- Machine metadata endpoints
- Environment-based configuration
- Swagger/OpenAPI documentation

## Tech Stack

- Python 3.11
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- Pandas
- Scikit-learn
- Uvicorn

## Project Structure

```text
app/
  api/          API routes
  core/         application configuration
  db/           database setup and SQLAlchemy models
  schemas/      Pydantic request/response schemas
  services/     business logic and prediction logic
scripts/        preprocessing and model training scripts
data/           local datasets, ignored by git
models/         local model artifacts, ignored by git
```

## API Endpoints

### Health

```http
GET /health
```

### Machines

```http
GET /machines
GET /machines/{machine_id}
GET /machines/{machine_id}/readings
```

### Readings

```http
POST /readings
GET /readings
GET /readings/{reading_id}
```

### Predictions

```http
POST /predictions/status
GET /predictions/history
```

### Alerts

```http
GET /alerts
GET /alerts/{alert_id}
PATCH /alerts/{alert_id}/resolve
```

### Dashboard

```http
GET /dashboard/summary
```

## Example Request

```json
{
  "machine_id": "MCH-001",
  "temperature_c": 78.5,
  "vibration_mm_s": 4.2,
  "pressure_bar": 5.1,
  "current_a": 28.4,
  "rpm": 1510,
  "voltage_v": 400,
  "power_kw": 19.5,
  "ambient_temp_c": 24,
  "humidity_pct": 55,
  "load_pct": 82
}
```

## Example Response

```json
{
  "reading_id": 1,
  "prediction_id": 1,
  "alert_id": 1,
  "machine_id": "MCH-001",
  "predicted_status": "critical",
  "confidence": 0.4658,
  "class_probabilities": {
    "critical": 0.4658,
    "normal": 0.1147,
    "warning": 0.4195
  },
  "is_anomaly": true,
  "message": "Critical equipment condition detected. Immediate inspection is recommended."
}
```

## Local Setup

Clone the repository:

```bash
git clone https://github.com/DanielPolus/industrial_sensor_anomaly_service.git
cd industrial_sensor_anomaly_service
```

Create and activate a virtual environment:

```bash
python -m venv .venv
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a local environment file:

```bash
copy .env.example .env
```

Run the API:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

Open Swagger documentation:

```text
http://127.0.0.1:8010/docs
```

## Data and Model Privacy

The public repository does not include:

- original client datasets;
- processed feature files;
- trained model artifacts;
- local SQLite database files;
- any client-specific or sensitive operational data.

These files were intentionally excluded from version control. The repository keeps the backend code, API structure, schemas, database layer, and service logic, while private project artifacts remain outside GitHub.

## My Role

I implemented the backend service structure, API endpoints, database models, request and response schemas, prediction workflow integration, alert logic, configuration handling, and local documentation.

## Short Description

Commercial freelance FastAPI project for industrial equipment monitoring, ML-based status prediction, prediction history, and maintenance alert management.
