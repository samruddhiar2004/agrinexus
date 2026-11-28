from datetime import datetime
import io
import csv
from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.telemetry import (
    TelemetryPayload,
    TelemetryResponse,
    TelemetryIngestionResult,
    TelemetryStatistics
)
from app.services.telemetry_service import TelemetryService

router = APIRouter(prefix="/telemetry", tags=["Telemetry"])


@router.post("", response_model=TelemetryIngestionResult, status_code=status.HTTP_201_CREATED)
def ingest_telemetry(
    payload: TelemetryPayload,
    db: Session = Depends(get_db)
):
    """
    Ingest real-time microclimate and soil sensor telemetry.
    Supports both Direct Local Ingestion and Azure IoT Hub processing pipelines.
    Runs automated threshold evaluations, flags anomalies, and registers active alerts.
    """
    reading, alerts_count, recs_count = TelemetryService.ingest_telemetry(db, payload)
    return TelemetryIngestionResult(
        status="success",
        reading_id=reading.reading_id,
        alerts_triggered=alerts_count,
        recommendations_triggered=recs_count,
        message=f"Telemetry recorded. {alerts_count} alert(s) evaluated, {recs_count} recommendation(s) generated."
    )


@router.post("/batch", status_code=status.HTTP_201_CREATED)
def ingest_telemetry_batch(
    payloads: List[TelemetryPayload],
    db: Session = Depends(get_db)
):
    """
    High-throughput batch ingestion for edge gateways or IoT multi-sensor hubs.
    Processes up to 100 telemetry payloads in a single high-efficiency transaction.
    """
    total_alerts = 0
    total_recs = 0
    reading_ids = []
    for p in payloads[:100]:
        reading, a_count, r_count = TelemetryService.ingest_telemetry(db, p)
        total_alerts += a_count
        total_recs += r_count
        reading_ids.append(reading.reading_id)
    return {
        "status": "success",
        "processed_count": len(reading_ids),
        "total_alerts": total_alerts,
        "total_recommendations": total_recs,
        "reading_ids": reading_ids
    }


@router.get("/latest", response_model=Optional[TelemetryResponse])
def get_latest_telemetry(
    greenhouse_id: Optional[str] = Query(None, description="Filter by greenhouse code, e.g. GH-001"),
    device_id: Optional[str] = Query(None, description="Filter by device ID, e.g. SOIL-001"),
    db: Session = Depends(get_db)
):
    """Fetch the latest telemetry packet recorded for a specific greenhouse or device."""
    return TelemetryService.get_latest_reading(db, greenhouse_id=greenhouse_id, device_id=device_id)


@router.get("/history", response_model=List[TelemetryResponse])
def get_telemetry_history(
    greenhouse_id: Optional[str] = Query(None, description="Filter by greenhouse code"),
    device_id: Optional[str] = Query(None, description="Filter by device ID"),
    start_time: Optional[datetime] = Query(None, description="ISO timestamp start filter"),
    end_time: Optional[datetime] = Query(None, description="ISO timestamp end filter"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """Retrieve chronologically sorted historical sensor readings with pagination."""
    return TelemetryService.get_historical_readings(
        db,
        greenhouse_id=greenhouse_id,
        device_id=device_id,
        start_time=start_time,
        end_time=end_time,
        limit=limit,
        offset=offset
    )


@router.get("/statistics", response_model=TelemetryStatistics)
def get_telemetry_statistics(
    greenhouse_id: str = Query("GH-001", description="Greenhouse code"),
    hours: int = Query(24, ge=1, le=720, description="Window size in hours"),
    db: Session = Depends(get_db)
):
    """Compute min, max, average, and latest metrics across sensor parameters for a sliding window."""
    return TelemetryService.compute_statistics(db, greenhouse_id=greenhouse_id, period_hours=hours)


@router.get("/export")
def export_telemetry_csv(
    greenhouse_id: str = Query("GH-001"),
    limit: int = Query(500, ge=1, le=5000),
    db: Session = Depends(get_db)
):
    """Export historical telemetry observations as an RFC 4180 CSV document."""
    readings = TelemetryService.get_historical_readings(
        db,
        greenhouse_id=greenhouse_id,
        limit=limit
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Reading_ID",
        "Timestamp_UTC",
        "Greenhouse_ID",
        "Device_ID",
        "Temperature_C",
        "Humidity_Percent",
        "Soil_Moisture_Percent",
        "Light_Lux",
        "Soil_pH",
        "Conductivity_mS_cm",
        "Is_Anomaly",
        "Anomaly_Notes"
    ])

    for r in readings:
        writer.writerow([
            r.reading_id,
            r.timestamp.isoformat() if r.timestamp else "",
            r.greenhouse_id,
            r.device_id,
            r.temperature,
            r.humidity,
            r.soil_moisture,
            r.light_intensity,
            r.soil_ph,
            r.ec,
            r.is_anomaly,
            r.anomaly_notes or ""
        ])

    csv_data = output.getvalue()
    filename = f"agrinexus_telemetry_{greenhouse_id}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )
