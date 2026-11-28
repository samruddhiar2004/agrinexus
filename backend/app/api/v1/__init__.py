from fastapi import APIRouter
from app.api.v1.greenhouse import router as greenhouse_router
from app.api.v1.devices import router as devices_router
from app.api.v1.telemetry import router as telemetry_router
from app.api.v1.alerts import router as alerts_router
from app.api.v1.recommendations import router as recommendations_router
from app.api.v1.analytics import router as analytics_router
from app.api.v1.system import router as system_router
from app.api.v1.actuators import router as actuators_router
from app.api.v1.websocket import router as ws_router

api_router = APIRouter()
api_router.include_router(greenhouse_router)
api_router.include_router(devices_router)
api_router.include_router(telemetry_router)
api_router.include_router(alerts_router)
api_router.include_router(recommendations_router)
api_router.include_router(analytics_router)
api_router.include_router(system_router)
api_router.include_router(actuators_router)
api_router.include_router(ws_router)
