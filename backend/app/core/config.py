import json
from typing import List, Union
from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application Info
    PROJECT_NAME: str = "AgriNexus"
    VERSION: str = "1.0.0"
    API_V1_PREFIX: str = "/api/v1"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "dev-secret-key-agrinexus-change-this-in-production-1234567890"

    # Database
    DATABASE_URL: str = "sqlite:///./agrinexus.db"
    # To use PostgreSQL locally or in Azure:
    # postgresql://agriuser:agripass123@localhost:5432/agrinexus_db

    # CORS Configuration
    CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:5173",
        "http://localhost:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:3000",
        "*"
    ]

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str):
            try:
                parsed = json.loads(v)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                return [origin.strip() for origin in v.split(",") if origin.strip()]
        elif isinstance(v, list):
            return v
        return ["*"]

    # Ingestion Mode: "LOCAL" or "AZURE"
    INGESTION_MODE: str = "LOCAL"

    # Azure Cloud Settings
    AZURE_IOT_HUB_CONNECTION_STRING: str = ""
    AZURE_IOT_DEVICE_CONNECTION_STRING: str = ""
    AZURE_STORAGE_CONNECTION_STRING: str = ""
    AZURE_STORAGE_CONTAINER_NAME: str = "agrinexus-data"
    AZURE_KEY_VAULT_URL: str = ""
    APPLICATIONINSIGHTS_CONNECTION_STRING: str = ""

    # Threshold defaults for alerts
    TEMP_MIN_ALERT: float = 15.0
    TEMP_MAX_ALERT: float = 35.0
    HUMIDITY_MIN_ALERT: float = 40.0
    HUMIDITY_MAX_ALERT: float = 85.0
    SOIL_MOISTURE_MIN_ALERT: float = 25.0
    SOIL_MOISTURE_MAX_ALERT: float = 85.0
    SOIL_PH_MIN_ALERT: float = 5.5
    SOIL_PH_MAX_ALERT: float = 7.5

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()
