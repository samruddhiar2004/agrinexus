# AgriNexus — System Architecture & Cloud Infrastructure

## 1. High-Level Architectural Diagram

```
+-----------------------------------------------------------------------------------------+
|                                    EDGE ENVIRONMENT                                     |
|                                                                                         |
|   +---------------------------------------------------------------------------------+   |
|   |                         IoT Virtual Sensor Simulator                            |   |
|   |   (Canopy Temp TEMP-001 | Substrate SOIL-001 | Optical PAR Station ENV-001)     |   |
|   +---------------------------------------------------------------------------------+   |
+------------------------------+---------------------------------------+------------------+
                               |                                       |
                     (Azure Mode: MQTT)                      (Local Mode: HTTP REST)
                               |                                       |
                               v                                       |
+----------------------------------------------------------+           |
|                    MICROSOFT AZURE                       |           |
|                                                          |           |
|  +------------------------+                              |           |
|  |     Azure IoT Hub      |                              |           |
|  | (Managed MQTT Gateway) |                              |           |
|  +-----------+------------+                              |           |
|              |                                           |           |
|              v                                           |           |
|  +------------------------+                              |           |
|  |  Event Processing Func |                              |           |
|  +-----------+------------+                              |           |
|              |                                           |           |
|              +-----------------------+                   |           |
|                                      |                   |           |
|                                      v                   v           |
|                      +---------------------------------------+       |
|                      |         Azure Container Apps          |       |
|                      |           (FastAPI Backend)           | <-----+
|                      +-------------------+-------------------+
|                                          |
|                 +------------------------+------------------------+
|                 |                                                 |
|                 v                                                 v
|  +------------------------------+               +----------------------------------+
|  | Azure Database for PostgreSQL|               |        Azure Blob Storage        |
|  |      (Flexible Server)       |               | (Cold-Tier Telemetry & Images)   |
|  +------------------------------+               +----------------------------------+
|                 ^
|                 | (REST API via HTTPS)
|                 |
|  +--------------+---------------+
|  |     Azure Container Apps     |
|  |    (React Vite Dashboard)    |
|  +------------------------------+
+-----------------------------------------------------------------------------------------+
```

## 2. Component Directory

| Component | Technology | Target Azure Service | Local Fallback |
| :--- | :--- | :--- | :--- |
| **Frontend** | React 18, Vite, TypeScript, Tailwind | Azure Container Apps / Static Web Apps | Local Vite Dev Server / Nginx container |
| **Backend** | Python 3.11+, FastAPI, Pydantic v2 | Azure Container Apps | Uvicorn (`http://localhost:8000`) |
| **Database** | PostgreSQL 15, PostGIS Ready | Azure Database for PostgreSQL Flexible Server | Local PostgreSQL / SQLite dev fallback |
| **Telemetry Ingestion** | Azure IoT Device SDK (MQTT) / REST | Azure IoT Hub | Direct HTTP POST `/api/v1/telemetry` |
| **Cold Storage** | Azure Blob Storage SDK | Azure Blob Storage | Local database JSON field |
| **Observability** | OpenTelemetry, Azure Monitor | Azure Application Insights & Log Analytics | Structured Python logging |
| **Secrets** | Azure Managed Identity | Azure Key Vault | Environment variables (`.env`) |

## 3. Data Flow & Intelligent Evaluation Pipeline

1. **Telemetry Generation**: Virtual sensors evaluate sinusoidal solar diurnal cycles and evapotranspiration equations, publishing a comprehensive JSON packet with temperature, humidity, soil moisture, light lux, pH, and EC.
2. **Ingestion**: The payload is received either via Azure IoT Hub message ingestion or direct HTTP POST to FastAPI.
3. **Anomaly & Bounds Checking**: Values are scanned for physical anomalies (e.g. invalid pH, sensor failure spikes).
4. **Automated Alert Engine**: Evaluates thresholds (temperature > 35°C or < 15°C, humidity > 85%, soil moisture < 25%, pH < 5.5). Deduplicates active alerts to prevent alarm fatigue.
5. **Crop Recommendation Engine**: Determines necessary precision intervention (e.g. drip irrigation cycle duration, ventilation purge, thermal screen deployment, acid buffer dosing).
6. **Visualization**: React dashboard live-polls every 5 seconds, updating multi-metric area charts, node battery states, and active incident tickers.
