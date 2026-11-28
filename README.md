# AgriNexus — Smart Agriculture & Greenhouse Intelligence Platform

[![Azure Ready](https://img.shields.io/badge/Azure-Cloud%20Ready-blue)](https://azure.microsoft.com/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.11+-009688)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript%20%2B%20Tailwind-61dafb)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL%20%2B%20PostGIS%20Ready-336791)](https://www.postgresql.org/)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions%20Passing-brightgreen)](https://github.com/samruddhiar2004/agrinexus/actions)

**AgriNexus** is an enterprise-grade precision agriculture intelligence platform designed to monitor greenhouse microclimates, analyze soil health, simulate IoT sensors, detect agronomic anomalies in real-time, generate automated crop protection alerts, and produce actionable irrigation and climate recommendations.

---

## ⚡ High-Performance Architecture (v1.4.0 Optimizations)

- **Route-Based Asynchronous Code Splitting**: Frontend pages (`Overview`, `Greenhouses`, `Devices`, `Analytics`, `Alerts`, `Recommendations`, `SystemStatus`) are dynamically loaded via `React.lazy()` and `<Suspense>`, reducing initial JS bundle entry size to only **17.6 kB** (6.0 kB gzipped).
- **Full-Duplex Real-Time WebSockets**: `/api/v1/ws/{greenhouse_id}` pushes telemetry live into the browser the instant virtual sensors transmit, with automated fallback to HTTP polling.
- **Growing Degree Days (GDD) & Harvest AI**: Dynamic phenological tracking ($GDD = \max(0, T_{avg} - T_{base})$), harvest readiness window estimation, and crop yield forecasting ($kg/m^2$ and metric tonnes).
- **SQLite WAL Mode & Connection Pooling**: Automatic Write-Ahead Logging (`PRAGMA journal_mode=WAL`) and concurrency timeouts eliminate database locks during high-frequency simulator bursts.
- **High-Throughput Batch Ingestion**: `/api/v1/telemetry/batch` endpoint ingests up to 100 multi-sensor packets in a single optimized database transaction.
- **GZip Compression Middleware**: Starlette/FastAPI HTTP response compression on all payloads >1,000 bytes.
- **Automated CI/CD Workflow**: Continuous integration testing via GitHub Actions running 13 backend unit tests and React TypeScript builds on every push and pull request.

---

## 🌟 Advanced Precision Agriculture Features (v1.2.0 Upgrade)

- **Vapor Pressure Deficit (VPD) Telemetry**: Computes agronomic VPD in kilopascals (kPa) from temperature and relative humidity using the Tetens equation, determining real-time transpiration drive and stomatal stress.
- **Multi-Vector Crop Pathogen Risk Index**: Continuous epidemiological risk modeling for **Botrytis cinerea (Gray Mold)**, **Powdery Mildew**, **Heat Stress / Tipburn**, and **Rootzone Hypoxia (Pythium)**.
- **Autonomous Closed-Loop Actuator Controls**: Real-time management of greenhouse physical equipment:
  - *Exhaust & Circulation Fans* (`FANS_01`)
  - *Precision Drip Fertigation Solenoid* (`VALVE_IRR_01`)
  - *Evaporative Misting / Fogging Nozzles* (`MIST_01`)
  - *Retractable Thermal & Optical Screen* (`SHADE_01`)
  - *Supplemental Horticultural LED Lighting* (`LED_GROW_01`)
  - Autonomous (AUTO) mode automatically executes recommendations, with a Manual Override mode for human operators.
- **RFC 4180 CSV Telemetry Export**: One-click download of timestamped environmental sensor audits for record-keeping and regulatory compliance.

---

## 🏗 Architecture & Dual-Ingestion Pipeline

AgriNexus natively supports two ingestion modes:

1. **Local Mode**: IoT virtual sensor simulator streams high-frequency microclimate telemetry directly to FastAPI REST endpoints.
2. **Azure Cloud Mode**: Telemetry streams securely into **Azure IoT Hub**, consumed by serverless Azure Functions or Event Processors, stored in **Azure Database for PostgreSQL Flexible Server**, and monitored via **Azure Application Insights**.

---

## 📦 Directory Structure

- `backend/` — FastAPI REST API, SQLAlchemy 2.0 ORM, Pydantic v2 schemas, Alembic migrations, Alert, Recommendation, Actuator & VPD Engines.
- `frontend/` — React 18, Vite, TypeScript, Tailwind CSS, Recharts analytics, Lucide icons, live VPD gauges, disease risk matrices, and actuator controls.
- `simulator/` — Python IoT virtual sensor simulator with realistic diurnal physics, drift models, and anomaly injection.
- `infrastructure/` — Azure Bicep IaC modules, Azure CLI automation scripts, architecture diagrams, and deployment guides.
- `docker-compose.yml` — Multi-container orchestration (FastAPI, React, PostgreSQL, IoT Simulator).
