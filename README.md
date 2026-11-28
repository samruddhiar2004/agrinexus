# AgriNexus — Smart Agriculture & Greenhouse Intelligence Platform

[![Azure Ready](https://img.shields.io/badge/Azure-Cloud%20Ready-blue)](https://azure.microsoft.com/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%7C%20Python%203.11+-009688)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%20%2B%20TypeScript%20%2B%20Tailwind-61dafb)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL%20%2B%20PostGIS%20Ready-336791)](https://www.postgresql.org/)

**AgriNexus** is an enterprise-grade precision agriculture intelligence platform designed to monitor greenhouse microclimates, analyze soil health, simulate IoT sensors, detect agronomic anomalies in real-time, generate automated crop protection alerts, and produce actionable irrigation and climate recommendations.

---

## 🏗 Architecture & Dual-Ingestion Pipeline

AgriNexus natively supports two ingestion modes:

1. **Local Mode**: IoT virtual sensor simulator streams high-frequency microclimate telemetry directly to FastAPI REST endpoints.
2. **Azure Cloud Mode**: Telemetry streams securely into **Azure IoT Hub**, consumed by serverless Azure Functions or Event Processors, stored in **Azure Database for PostgreSQL Flexible Server**, and monitored via **Azure Application Insights**.

---

## 📦 Directory Structure

- `backend/` — FastAPI REST API, SQLAlchemy 2.0 ORM, Pydantic v2 schemas, Alembic migrations, Alert & Recommendation Engines.
- `frontend/` — React 18, Vite, TypeScript, Tailwind CSS, Recharts analytics, Lucide icons.
- `simulator/` — Python IoT virtual sensor simulator with realistic diurnal physics, drift models, and anomaly injection.
- `infrastructure/` — Azure Bicep IaC modules, Azure CLI automation scripts, architecture diagrams, and deployment guides.
- `docker-compose.yml` — Multi-container orchestration (FastAPI, React, PostgreSQL, IoT Simulator).
