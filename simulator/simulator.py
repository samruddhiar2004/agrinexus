import argparse
import json
import logging
import time
import sys
from datetime import datetime
from typing import Dict, Any, List, Optional

# Attempt imports with robust fallbacks
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    import urllib.request
    HAS_REQUESTS = False

from config import (
    DEFAULT_BACKEND_URL,
    DEFAULT_INTERVAL_SECONDS,
    DEFAULT_GREENHOUSE_ID,
    INGESTION_MODE,
    VIRTUAL_DEVICES,
    AZURE_IOT_HUB_DEVICE_CONNECTION_STRING
)
from sensor_generator import SensorPhysicsModel

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [SIMULATOR] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("agrinexus.simulator")


class AgriNexusSimulator:
    def __init__(
        self,
        backend_url: str = DEFAULT_BACKEND_URL,
        greenhouse_id: str = DEFAULT_GREENHOUSE_ID,
        interval: float = DEFAULT_INTERVAL_SECONDS,
        mode: str = INGESTION_MODE,
        anomaly_mode: str = "none",
        batch_mode: bool = False
    ):
        self.backend_url = backend_url
        self.greenhouse_id = greenhouse_id
        self.interval = interval
        self.mode = mode.upper()
        self.anomaly_mode = anomaly_mode if anomaly_mode != "none" else None
        self.batch_mode = batch_mode
        self.physics = SensorPhysicsModel(greenhouse_id=greenhouse_id)
        self.azure_client = None

        if self.mode == "AZURE":
            self._init_azure_client()

    def transmit_batch(self, payloads: List[Dict[str, Any]]) -> bool:
        """Transmit a batch of telemetry packets in a single request for optimal edge gateway efficiency."""
        batch_url = self.backend_url.rstrip("/") + "/batch"
        try:
            if HAS_REQUESTS:
                resp = requests.post(batch_url, json=payloads, timeout=5.0)
                if resp.status_code in [200, 201]:
                    data = resp.json()
                    logger.info(
                        f"🚀 [BATCH INGESTION] Dispatched {data.get('processed_count')} device readings in 1 request. "
                        f"Alerts: {data.get('total_alerts')}, Recs: {data.get('total_recommendations')}"
                    )
                    return True
                else:
                    logger.warning(f"Batch ingestion failed: HTTP {resp.status_code} - {resp.text}")
                    return False
            else:
                req = urllib.request.Request(
                    batch_url,
                    data=json.dumps(payloads).encode("utf-8"),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=5.0) as response:
                    return response.status in [200, 201]
        except Exception as e:
            logger.error(f"Batch transmission error: {e}")
            return False

    def _init_azure_client(self):
        """Initialize Azure IoT Hub Device Client if configured."""
        if not AZURE_IOT_HUB_DEVICE_CONNECTION_STRING:
            logger.warning(
                "AZURE mode requested but AZURE_IOT_DEVICE_CONNECTION_STRING is empty. "
                "Defaulting to LOCAL ingestion fallback."
            )
            self.mode = "LOCAL"
            return

        try:
            from azure.iot.device import IoTHubDeviceClient
            self.azure_client = IoTHubDeviceClient.create_from_connection_string(
                AZURE_IOT_HUB_DEVICE_CONNECTION_STRING
            )
            self.azure_client.connect()
            logger.info("Connected to Azure IoT Hub device endpoint.")
        except Exception as e:
            logger.error(f"Failed to connect to Azure IoT Hub: {e}. Falling back to LOCAL mode.")
            self.mode = "LOCAL"

    def transmit_telemetry(self, payload: Dict[str, Any]) -> bool:
        """Transmit telemetry payload via selected mode (LOCAL or AZURE)."""
        if self.mode == "AZURE" and self.azure_client:
            try:
                from azure.iot.device import Message
                msg = Message(json.dumps(payload))
                msg.content_encoding = "utf-8"
                msg.content_type = "application/json"
                msg.custom_properties["greenhouse_id"] = payload["greenhouse_id"]
                msg.custom_properties["device_id"] = payload["device_id"]
                self.azure_client.send_message(msg)
                logger.info(f"☁ [AZURE IoT Hub] Sent from {payload['device_id']}: Temp={payload['temperature']}°C, Moist={payload['soil_moisture']}%")
                return True
            except Exception as e:
                logger.error(f"Error publishing to Azure IoT Hub: {e}")
                return False

        # LOCAL MODE: Direct HTTP POST to FastAPI backend
        try:
            if HAS_REQUESTS:
                resp = requests.post(self.backend_url, json=payload, timeout=5.0)
                if resp.status_code in [200, 201]:
                    data = resp.json()
                    alerts = data.get("alerts_triggered", 0)
                    recs = data.get("recommendations_triggered", 0)
                    alert_tag = f" 🚨 [{alerts} ALERTS]" if alerts > 0 else ""
                    rec_tag = f" 💡 [{recs} RECS]" if recs > 0 else ""
                    vpd = self.physics.get_vpd(payload['temperature'] or 24.0, payload['humidity'] or 60.0)
                    logger.info(
                        f"🌱 [LOCAL API] {payload['device_id']} -> {payload['greenhouse_id']} | "
                        f"Temp={payload['temperature']}°C Hum={payload['humidity']}% Moist={payload['soil_moisture']}% "
                        f"VPD={vpd}kPa pH={payload['soil_ph']} EC={payload['ec']} Lux={payload['light_intensity']}{alert_tag}{rec_tag}"
                    )
                    return True
                else:
                    logger.warning(f"Backend rejected telemetry ({resp.status_code}): {resp.text}")
                    return False
            else:
                data_bytes = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(
                    self.backend_url,
                    data=data_bytes,
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=5.0) as resp:
                    logger.info(f"🌱 [LOCAL API] Sent {payload['device_id']} status {resp.status}")
                    return True
        except Exception as e:
            logger.warning(f"Could not reach backend at {self.backend_url}: {e}")
            return False

    def run_cycle(self) -> int:
        """Run a single transmission cycle across all configured virtual devices."""
        sent_count = 0
        devices = [d for d in VIRTUAL_DEVICES if d["greenhouse_id"] == self.greenhouse_id]
        if not devices:
            devices = VIRTUAL_DEVICES

        if self.batch_mode and self.mode == "LOCAL":
            payloads = [
                self.physics.generate_reading(
                    device_id=dev["device_id"],
                    anomaly_mode=self.anomaly_mode
                )
                for dev in devices
            ]
            if self.transmit_batch(payloads):
                return len(payloads)
            return 0

        for dev in devices:
            payload = self.physics.generate_reading(
                device_id=dev["device_id"],
                anomaly_mode=self.anomaly_mode
            )
            success = self.transmit_telemetry(payload)
            if success:
                sent_count += 1
            # Small stagger between devices on the same bus
            time.sleep(0.2)
        return sent_count

    def start(self, cycles: Optional[int] = None):
        """Start the continuous simulation loop."""
        logger.info("=" * 65)
        logger.info(f"AGRINEXUS IoT SENSOR SIMULATOR ACTIVE")
        logger.info(f"Target Greenhouse : {self.greenhouse_id}")
        logger.info(f"Ingestion Mode    : {self.mode}")
        logger.info(f"Transmission Target: {self.backend_url if self.mode == 'LOCAL' else 'Azure IoT Hub'}")
        logger.info(f"Sampling Frequency : Every {self.interval} seconds")
        logger.info(f"Anomaly Simulation : {self.anomaly_mode or 'None (Normal Baseline)'}")
        logger.info("=" * 65)

        iteration = 0
        try:
            while True:
                iteration += 1
                self.run_cycle()

                if cycles and iteration >= cycles:
                    logger.info(f"Completed {iteration} simulation cycles.")
                    break

                time.sleep(self.interval)
        except KeyboardInterrupt:
            logger.info("Simulator stopped by user.")
        finally:
            if self.azure_client:
                self.azure_client.shutdown()


def main():
    parser = argparse.ArgumentParser(description="AgriNexus IoT Virtual Sensor Simulator")
    parser.add_argument("--mode", choices=["local", "azure"], default="local", help="Ingestion destination mode")
    parser.add_argument("--backend-url", default=DEFAULT_BACKEND_URL, help="FastAPI backend URL for local mode")
    parser.add_argument("--interval", type=float, default=DEFAULT_INTERVAL_SECONDS, help="Interval between cycles in seconds")
    parser.add_argument("--greenhouse", default=DEFAULT_GREENHOUSE_ID, help="Target greenhouse code (e.g. GH-001)")
    parser.add_argument(
        "--anomaly",
        choices=["none", "heatwave", "drought", "cold", "humidity_spike", "acidic_soil", "alkaline_soil", "excess_moisture"],
        default="none",
        help="Simulate abnormal environmental condition"
    )
    parser.add_argument("--cycles", type=int, default=None, help="Stop after N cycles (default runs indefinitely)")
    parser.add_argument("--single-shot", action="store_true", help="Transmit once and exit")
    parser.add_argument("--batch", action="store_true", help="Send all device readings in a single high-throughput batch request")

    args = parser.parse_args()

    cycles = 1 if args.single_shot else args.cycles

    simulator = AgriNexusSimulator(
        backend_url=args.backend_url,
        greenhouse_id=args.greenhouse,
        interval=args.interval,
        mode=args.mode,
        anomaly_mode=args.anomaly,
        batch_mode=args.batch
    )
    simulator.start(cycles=cycles)


if __name__ == "__main__":
    main()
