import os
from typing import Dict, Any

DEFAULT_BACKEND_URL = os.getenv("FASTAPI_BACKEND_URL", "http://localhost:8000/api/v1/telemetry")
DEFAULT_INTERVAL_SECONDS = float(os.getenv("SIMULATOR_INTERVAL_SECONDS", "5.0"))
DEFAULT_GREENHOUSE_ID = os.getenv("DEFAULT_GREENHOUSE_ID", "GH-001")
INGESTION_MODE = os.getenv("INGESTION_MODE", "LOCAL").upper()

# Azure IoT Hub Connection strings
AZURE_IOT_HUB_DEVICE_CONNECTION_STRING = os.getenv("AZURE_IOT_DEVICE_CONNECTION_STRING", "")

VIRTUAL_DEVICES = [
    {
        "device_id": "TEMP-001",
        "name": "Canopy Air Temp & RH Sensor",
        "primary_type": "CLIMATE",
        "greenhouse_id": "GH-001"
    },
    {
        "device_id": "SOIL-001",
        "name": "Substrate Moisture & EC Probe",
        "primary_type": "SOIL",
        "greenhouse_id": "GH-001"
    },
    {
        "device_id": "ENV-001",
        "name": "Optical PAR & Multi-Environment Station",
        "primary_type": "ENVIRONMENTAL",
        "greenhouse_id": "GH-001"
    }
]
