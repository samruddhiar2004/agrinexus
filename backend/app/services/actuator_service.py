import logging
from datetime import datetime, timezone
from typing import Dict, List, Any

logger = logging.getLogger("agrinexus.actuators")

# Initial actuator state store (keyed by greenhouse_id)
_ACTUATORS_STORE: Dict[str, Dict[str, Any]] = {
    "GH-001": {
        "mode": "AUTO",
        "actuators": [
            {
                "id": "FANS_01",
                "name": "Exhaust & Canopy Airflow Fans",
                "type": "VENTILATION",
                "state": "OFF",
                "auto_rule": "Activates when Air Temp > 28°C or RH > 75%",
                "last_switched": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": "VALVE_IRR_01",
                "name": "Precision Drip Fertigation Solenoid",
                "type": "IRRIGATION",
                "state": "CLOSED",
                "auto_rule": "Opens when Soil Moisture < 35%",
                "last_switched": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": "MIST_01",
                "name": "High-Pressure Evaporative Misting Nozzles",
                "type": "COOLING_HUMIDITY",
                "state": "OFF",
                "auto_rule": "Activates when Temp > 32°C and Humidity < 45%",
                "last_switched": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": "SHADE_01",
                "name": "Retractable Thermal & Optical Screen",
                "type": "SHADING",
                "state": "RETRACTED",
                "auto_rule": "Deploys when Solar Irradiance > 50,000 Lux",
                "last_switched": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": "LED_GROW_01",
                "name": "Photoperiod Supplemental LED Spectrum",
                "type": "LIGHTING",
                "state": "OFF",
                "auto_rule": "Activates when Natural Solar Lux < 1,500 during day",
                "last_switched": datetime.now(timezone.utc).isoformat()
            }
        ]
    }
}


class ActuatorService:
    @staticmethod
    def get_actuators(greenhouse_id: str = "GH-001") -> Dict[str, Any]:
        """Retrieve actuator states and control mode for a greenhouse."""
        if greenhouse_id not in _ACTUATORS_STORE:
            # Clone default configuration
            _ACTUATORS_STORE[greenhouse_id] = {
                "mode": "AUTO",
                "actuators": [
                    {
                        "id": "FANS_01",
                        "name": "Exhaust & Canopy Airflow Fans",
                        "type": "VENTILATION",
                        "state": "OFF",
                        "auto_rule": "Activates when Air Temp > 28°C or RH > 75%",
                        "last_switched": datetime.now(timezone.utc).isoformat()
                    },
                    {
                        "id": "VALVE_IRR_01",
                        "name": "Precision Drip Fertigation Solenoid",
                        "type": "IRRIGATION",
                        "state": "CLOSED",
                        "auto_rule": "Opens when Soil Moisture < 35%",
                        "last_switched": datetime.now(timezone.utc).isoformat()
                    },
                    {
                        "id": "MIST_01",
                        "name": "High-Pressure Evaporative Misting Nozzles",
                        "type": "COOLING_HUMIDITY",
                        "state": "OFF",
                        "auto_rule": "Activates when Temp > 32°C and Humidity < 45%",
                        "last_switched": datetime.now(timezone.utc).isoformat()
                    },
                    {
                        "id": "SHADE_01",
                        "name": "Retractable Thermal & Optical Screen",
                        "type": "SHADING",
                        "state": "RETRACTED",
                        "auto_rule": "Deploys when Solar Irradiance > 50,000 Lux",
                        "last_switched": datetime.now(timezone.utc).isoformat()
                    }
                ]
            }
        return _ACTUATORS_STORE[greenhouse_id]

    @staticmethod
    def toggle_actuator(greenhouse_id: str, actuator_id: str, target_state: str = None) -> Dict[str, Any]:
        """Manually toggle or set an actuator's operational state."""
        gh_data = ActuatorService.get_actuators(greenhouse_id)
        for act in gh_data["actuators"]:
            if act["id"] == actuator_id:
                if target_state:
                    act["state"] = target_state
                else:
                    # Toggle logic
                    if act["state"] in ["ON", "OPEN", "DEPLOYED"]:
                        act["state"] = "CLOSED" if "VALVE" in actuator_id else ("RETRACTED" if "SHADE" in actuator_id else "OFF")
                    else:
                        act["state"] = "OPEN" if "VALVE" in actuator_id else ("DEPLOYED" if "SHADE" in actuator_id else "ON")
                act["last_switched"] = datetime.now(timezone.utc).isoformat()
                logger.info(f"Actuator {actuator_id} switched to {act['state']} in {greenhouse_id}")
                return act
        raise ValueError(f"Actuator {actuator_id} not found in {greenhouse_id}")

    @staticmethod
    def set_control_mode(greenhouse_id: str, mode: str) -> str:
        """Switch between AUTO and MANUAL control mode."""
        clean_mode = mode.upper()
        if clean_mode not in ["AUTO", "MANUAL"]:
            raise ValueError("Mode must be AUTO or MANUAL")
        gh_data = ActuatorService.get_actuators(greenhouse_id)
        gh_data["mode"] = clean_mode
        logger.info(f"Greenhouse {greenhouse_id} actuator mode set to {clean_mode}")
        return clean_mode

    @staticmethod
    def evaluate_auto_rules(greenhouse_id: str, temp: float, humidity: float, moisture: float, lux: float):
        """Automatically adjust actuators when in AUTO mode based on live sensor telemetry."""
        gh_data = ActuatorService.get_actuators(greenhouse_id)
        if gh_data["mode"] != "AUTO":
            return

        now_str = datetime.now(timezone.utc).isoformat()
        for act in gh_data["actuators"]:
            if act["id"] == "FANS_01":
                new_state = "ON" if (temp and temp > 28.0) or (humidity and humidity > 75.0) else "OFF"
                if act["state"] != new_state:
                    act["state"] = new_state
                    act["last_switched"] = now_str
            elif act["id"] == "VALVE_IRR_01":
                new_state = "OPEN" if (moisture and moisture < 35.0) else "CLOSED"
                if act["state"] != new_state:
                    act["state"] = new_state
                    act["last_switched"] = now_str
            elif act["id"] == "MIST_01":
                new_state = "ON" if (temp and temp > 32.0 and humidity and humidity < 45.0) else "OFF"
                if act["state"] != new_state:
                    act["state"] = new_state
                    act["last_switched"] = now_str
            elif act["id"] == "SHADE_01":
                new_state = "DEPLOYED" if (lux and lux > 50000.0) or (temp and temp > 33.0) else "RETRACTED"
                if act["state"] != new_state:
                    act["state"] = new_state
                    act["last_switched"] = now_str
            elif act["id"] == "LED_GROW_01":
                new_state = "ON" if (lux and lux < 1500.0 and 6 <= datetime.now(timezone.utc).hour <= 18) else "OFF"
                if act["state"] != new_state:
                    act["state"] = new_state
                    act["last_switched"] = now_str
