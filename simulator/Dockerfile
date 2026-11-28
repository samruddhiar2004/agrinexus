FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FASTAPI_BACKEND_URL="http://backend:8000/api/v1/telemetry"
ENV SIMULATOR_INTERVAL_SECONDS="5.0"
ENV DEFAULT_GREENHOUSE_ID="GH-001"
ENV INGESTION_MODE="LOCAL"

CMD ["python", "simulator.py", "--mode", "local", "--interval", "5.0"]
