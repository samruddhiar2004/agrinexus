import os
import sys

# Ensure backend root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from typing import Generator
from fastapi.testclient import TestClient
from app.main import app
from app.core.database import SessionLocal, init_db
from app.core.seed import seed_initial_data
from app.models import Greenhouse, Device, Alert, SensorReading, Recommendation

try:
    import pytest
    has_pytest = True
except ImportError:
    has_pytest = False


def setup_module():
    init_db()
    with SessionLocal() as db:
        seed_initial_data(db)


def get_client() -> TestClient:
    return TestClient(app)


def test_health_check(client=None):
    client = client or get_client()
    response = client.get("/health")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "AgriNexus"
    print("✓ test_health_check passed")


def test_system_status(client=None):
    client = client or get_client()
    response = client.get("/api/v1/system/status")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    data = response.json()
    assert data["status"] == "healthy"
    assert data["total_greenhouses"] >= 1
    assert data["total_devices"] >= 1
    print("✓ test_system_status passed")


def test_list_greenhouses(client=None):
    client = client or get_client()
    response = client.get("/api/v1/greenhouses")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 2
    codes = [gh["code"] for gh in data]
    assert "GH-001" in codes
    print("✓ test_list_greenhouses passed")


def test_create_greenhouse(client=None):
    client = client or get_client()
    payload = {
        "name": "Gamma Hydroponic Lab",
        "code": "GH-003",
        "location_name": "East Research Wing",
        "crop_type": "Strawberries",
        "area_sqm": 600.0,
        "target_temp_min": 16.0,
        "target_temp_max": 24.0
    }
    response = client.post("/api/v1/greenhouses", json=payload)
    assert response.status_code in [201, 409]
    if response.status_code == 201:
        data = response.json()
        assert data["code"] == "GH-003"
    print("✓ test_create_greenhouse passed")


def test_list_devices(client=None):
    client = client or get_client()
    response = client.get("/api/v1/devices?greenhouse_id=GH-001")
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 3
    device_ids = [d["device_id"] for d in data]
    assert "TEMP-001" in device_ids
    assert "SOIL-001" in device_ids
    assert "ENV-001" in device_ids
    print("✓ test_list_devices passed")


def test_telemetry_normal_ingestion(client=None):
    client = client or get_client()
    payload = {
        "greenhouse_id": "GH-001",
        "device_id": "TEMP-001",
        "temperature": 23.5,
        "humidity": 62.0,
        "soil_moisture": 55.0,
        "light_intensity": 850.0,
        "soil_ph": 6.4,
        "ec": 1.5
    }
    response = client.post("/api/v1/telemetry", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["status"] == "success"
    assert "reading_id" in data
    print("✓ test_telemetry_normal_ingestion passed")


def test_telemetry_high_temperature_alert_trigger(client=None):
    client = client or get_client()
    # Temp > 35°C should trigger critical alert and ventilation recommendation
    payload = {
        "greenhouse_id": "GH-001",
        "device_id": "TEMP-001",
        "temperature": 38.5,
        "humidity": 65.0,
        "soil_moisture": 50.0,
        "light_intensity": 1200.0,
        "soil_ph": 6.5,
        "ec": 1.4
    }
    response = client.post("/api/v1/telemetry", json=payload)
    assert response.status_code == 201

    # Verify active alerts contains high_temperature
    alerts_resp = client.get("/api/v1/alerts/active?greenhouse_id=GH-001")
    assert alerts_resp.status_code == 200
    active_alerts = alerts_resp.json()
    conditions = [a["condition"] for a in active_alerts]
    assert "high_temperature" in conditions
    print("✓ test_telemetry_high_temperature_alert_trigger passed")


def test_telemetry_low_soil_moisture_irrigation_recommendation(client=None):
    client = client or get_client()
    # Soil moisture < 25% should trigger alert and irrigation recommendation
    payload = {
        "greenhouse_id": "GH-001",
        "device_id": "SOIL-001",
        "temperature": 24.0,
        "humidity": 55.0,
        "soil_moisture": 18.2,
        "light_intensity": 600.0,
        "soil_ph": 6.2,
        "ec": 1.2
    }
    response = client.post("/api/v1/telemetry", json=payload)
    assert response.status_code == 201

    # Verify recommendations
    recs_resp = client.get("/api/v1/recommendations?greenhouse_id=GH-001")
    assert recs_resp.status_code == 200
    recs = recs_resp.json()
    assert len(recs) > 0
    categories = [r["category"] for r in recs]
    assert "IRRIGATION" in categories
    print("✓ test_telemetry_low_soil_moisture_irrigation_recommendation passed")


def test_resolve_alert(client=None):
    client = client or get_client()
    alerts_resp = client.get("/api/v1/alerts/active?greenhouse_id=GH-001")
    assert alerts_resp.status_code == 200
    active_alerts = alerts_resp.json()
    if len(active_alerts) > 0:
        alert_id = active_alerts[0]["alert_id"]
        resolve_resp = client.patch(
            f"/api/v1/alerts/{alert_id}/resolve",
            json={"resolved_by": "Test Agronomist", "notes": "Verified by sensor recalibration"}
        )
        assert resolve_resp.status_code == 200
        resolved_data = resolve_resp.json()
        assert resolved_data["status"] == "RESOLVED"
    print("✓ test_resolve_alert passed")


def test_actuators_and_vpd(client=None):
    client = client or get_client()
    # 1. Fetch Actuators
    act_resp = client.get("/api/v1/actuators?greenhouse_id=GH-001")
    assert act_resp.status_code == 200
    data = act_resp.json()
    assert "actuators" in data
    assert len(data["actuators"]) >= 4

    # 2. Toggle Fan
    toggle_resp = client.post("/api/v1/actuators/FANS_01/toggle", json={"greenhouse_id": "GH-001"})
    assert toggle_resp.status_code == 200
    assert toggle_resp.json()["status"] == "success"

    # 3. Diagnostics (VPD & Disease risks)
    diag_resp = client.get("/api/v1/actuators/diagnostics/vpd-disease-risk?greenhouse_id=GH-001")
    assert diag_resp.status_code == 200
    diag = diag_resp.json()
    assert "vpd" in diag
    assert "disease_risks" in diag
    assert "vpd_kpa" in diag["vpd"]
    print("✓ test_actuators_and_vpd passed")


def test_telemetry_csv_export(client=None):
    client = client or get_client()
    export_resp = client.get("/api/v1/telemetry/export?greenhouse_id=GH-001&limit=50")
    assert export_resp.status_code == 200
    assert "text/csv" in export_resp.headers.get("content-type", "")
    assert "Reading_ID" in export_resp.text
    print("✓ test_telemetry_csv_export passed")


def test_telemetry_batch_ingestion(client=None):
    client = client or get_client()
    payloads = [
        {
            "greenhouse_id": "GH-001",
            "device_id": "TEMP-001",
            "temperature": 24.2,
            "humidity": 62.0,
            "soil_moisture": 55.0,
            "light_intensity": 12000.0,
            "soil_ph": 6.5,
            "ec": 1.4
        },
        {
            "greenhouse_id": "GH-001",
            "device_id": "SOIL-001",
            "temperature": 24.0,
            "humidity": 63.0,
            "soil_moisture": 54.0,
            "light_intensity": 11500.0,
            "soil_ph": 6.4,
            "ec": 1.4
        }
    ]
    resp = client.post("/api/v1/telemetry/batch", json=payloads)
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "success"
    assert data["processed_count"] == 2
    assert len(data["reading_ids"]) == 2
    print("✓ test_telemetry_batch_ingestion passed")


def test_crop_forecast(client=None):
    client = client or get_client()
    resp = client.get("/api/v1/actuators/forecast/GH-001")
    assert resp.status_code == 200
    data = resp.json()
    assert "phenological_stage" in data
    assert "accumulated_gdd" in data
    assert "projected_yield_kg_sqm" in data
    print("✓ test_crop_forecast passed")


if __name__ == "__main__":
    setup_module()
    c = get_client()
    test_health_check(c)
    test_system_status(c)
    test_list_greenhouses(c)
    test_create_greenhouse(c)
    test_list_devices(c)
    test_telemetry_normal_ingestion(c)
    test_telemetry_high_temperature_alert_trigger(c)
    test_telemetry_low_soil_moisture_irrigation_recommendation(c)
    test_resolve_alert(c)
    test_actuators_and_vpd(c)
    test_telemetry_csv_export(c)
    test_telemetry_batch_ingestion(c)
    test_crop_forecast(c)
    print("\n==================================")
    print("ALL 13 TESTS PASSED SUCCESSFULLY!")
    print("==================================")
