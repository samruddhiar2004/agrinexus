import json
import logging
from typing import Dict, Any, Optional
from app.core.config import settings

logger = logging.getLogger("agrinexus.azure_iot")


class AzureIoTHubIntegration:
    """
    Handles communication with Azure IoT Hub when running in AZURE mode.
    Gracefully handles local environments without active Azure credentials.
    """

    def __init__(self):
        self.connection_string = settings.AZURE_IOT_HUB_CONNECTION_STRING
        self.device_connection_string = settings.AZURE_IOT_DEVICE_CONNECTION_STRING
        self._is_available = bool(self.connection_string or self.device_connection_string)

    @property
    def is_configured(self) -> bool:
        return self._is_available

    def send_telemetry_to_cloud(self, telemetry_data: Dict[str, Any]) -> bool:
        """
        Send a telemetry message to Azure IoT Hub using device client.
        """
        if not self._is_available:
            logger.debug("Azure IoT Hub credentials not set. Operating in local mode.")
            return False

        try:
            from azure.iot.device import IoTHubDeviceClient, Message

            client = IoTHubDeviceClient.create_from_connection_string(self.device_connection_string)
            client.connect()

            msg = Message(json.dumps(telemetry_data))
            msg.content_encoding = "utf-8"
            msg.content_type = "application/json"
            msg.custom_properties["greenhouse_id"] = telemetry_data.get("greenhouse_id", "GH-001")
            msg.custom_properties["device_id"] = telemetry_data.get("device_id", "UNKNOWN")

            client.send_message(msg)
            client.shutdown()
            logger.info(f"Successfully transmitted telemetry for {telemetry_data.get('device_id')} to Azure IoT Hub.")
            return True
        except ImportError:
            logger.warning("azure-iot-device package not installed. Skipping cloud push.")
            return False
        except Exception as e:
            logger.error(f"Failed to transmit message to Azure IoT Hub: {e}")
            return False


azure_iot_service = AzureIoTHubIntegration()
