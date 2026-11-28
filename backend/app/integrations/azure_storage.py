import json
import logging
from datetime import datetime, timezone
from typing import Optional, Dict, Any
from app.core.config import settings

logger = logging.getLogger("agrinexus.azure_storage")


class AzureBlobStorageIntegration:
    """
    Manages long-term telemetry cold-tier archiving and file attachments in Azure Blob Storage.
    """

    def __init__(self):
        self.conn_str = settings.AZURE_STORAGE_CONNECTION_STRING
        self.container_name = settings.AZURE_STORAGE_CONTAINER_NAME
        self._is_available = bool(self.conn_str)

    @property
    def is_configured(self) -> bool:
        return self._is_available

    def archive_telemetry_batch(self, greenhouse_id: str, data: Dict[str, Any]) -> Optional[str]:
        """
        Save a batch of telemetry as JSON into Blob Storage.
        Returns the blob URL if successful.
        """
        if not self._is_available:
            logger.debug("Azure Blob Storage not configured. Skipping cloud archival.")
            return None

        try:
            from azure.storage.blob import BlobServiceClient

            blob_service_client = BlobServiceClient.from_connection_string(self.conn_str)
            container_client = blob_service_client.get_container_client(self.container_name)
            if not container_client.exists():
                container_client.create_container()

            timestamp_str = datetime.now(timezone.utc).strftime("%Y/%m/%d/%H%M%S")
            blob_name = f"telemetry/{greenhouse_id}/{timestamp_str}.json"
            blob_client = container_client.get_blob_client(blob_name)

            blob_client.upload_blob(json.dumps(data), overwrite=True)
            logger.info(f"Archived telemetry batch to blob: {blob_name}")
            return blob_client.url
        except ImportError:
            logger.warning("azure-storage-blob package not installed.")
            return None
        except Exception as e:
            logger.error(f"Failed to archive to Azure Blob Storage: {e}")
            return None


azure_blob_service = AzureBlobStorageIntegration()
