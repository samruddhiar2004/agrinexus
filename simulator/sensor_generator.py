import math
import random
from datetime import datetime, timezone
from typing import Dict, Any, Optional


class SensorPhysicsModel:
    """
    Simulates realistic greenhouse physics including diurnal solar cycles,
    thermal inertia, evapotranspiration moisture depletion, and stochastic micro-fluctuations.
    """

    def __init__(self, greenhouse_id: str = "GH-001"):
        self.greenhouse_id = greenhouse_id
        # State memory to ensure realistic continuous transitions rather than erratic jumps
        self.current_soil_moisture = 58.0
        self.current_ph = 6.45
        self.current_ec = 1.45
        self.irrigation_active = False

    def get_vpd(self, temp: float, hum: float) -> float:
        """Calculate Vapor Pressure Deficit in kPa."""
        vp_sat = 0.61078 * math.exp((17.27 * temp) / (temp + 237.3))
        vp_air = vp_sat * (hum / 100.0)
        return round(max(0.0, vp_sat - vp_air), 2)

    def generate_reading(
        self,
        device_id: str,
        anomaly_mode: Optional[str] = None,
        simulate_missing_field: bool = False
    ) -> Dict[str, Any]:
        """Generate a realistic telemetry packet according to time of day and anomaly injection."""
        now = datetime.now(timezone.utc)
        hour_float = now.hour + (now.minute / 60.0) + (now.second / 3600.0)

        # 1. Diurnal cycle model (Peak temp/light at 14:00, coolest at 05:00)
        # Solar angle factor (-1 to +1)
        solar_factor = math.sin((hour_float - 8.0) * math.pi / 12.0)

        # Base temperature: 23°C average, oscillates between 18°C night and 28°C day
        base_temp = 23.0 + (5.5 * solar_factor) + random.uniform(-0.4, 0.4)

        # Relative humidity: typically inverse to air temperature
        base_humidity = 68.0 - (15.0 * solar_factor) + random.uniform(-1.0, 1.0)
        base_humidity = max(30.0, min(95.0, base_humidity))

        # Solar PAR / Light lux (0 at night, up to 75,000 lux at noon)
        if 6.0 <= hour_float <= 18.5:
            # Daytime sunlight curve
            day_fraction = (hour_float - 6.0) / 12.5
            lux_factor = math.sin(day_fraction * math.pi)
            light_intensity = round(lux_factor * 65000.0 + random.uniform(-800, 800), 1)
            light_intensity = max(0.0, light_intensity)
        else:
            # Night or low-light supplementary LED
            light_intensity = round(random.choice([0.0, 0.0, 25.0, 50.0]), 1)

        # Soil moisture dynamics: continuous gradual depletion
        if self.irrigation_active:
            self.current_soil_moisture += random.uniform(1.5, 3.0)
            if self.current_soil_moisture >= 68.0:
                self.irrigation_active = False
        else:
            # Evapotranspiration depletion (faster in warm day, slower at night)
            evap_rate = 0.08 if solar_factor > 0 else 0.02
            self.current_soil_moisture -= evap_rate + random.uniform(0.0, 0.02)
            # Automatic demo replenishment when it gets dry naturally unless in drought mode
            if self.current_soil_moisture < 32.0 and anomaly_mode != "drought":
                self.irrigation_active = True

        # Soil pH with slow Brownian drift
        self.current_ph += random.uniform(-0.02, 0.02)
        self.current_ph = max(5.0, min(8.0, self.current_ph))

        # EC (Electrical Conductivity)
        self.current_ec += random.uniform(-0.01, 0.01)
        self.current_ec = max(0.8, min(2.8, self.current_ec))

        # Initialize telemetry values
        temp_val = round(base_temp, 1)
        hum_val = round(base_humidity, 1)
        moist_val = round(self.current_soil_moisture, 1)
        lux_val = light_intensity
        ph_val = round(self.current_ph, 2)
        ec_val = round(self.current_ec, 2)

        # 2. Inject deliberate anomalies if requested
        if anomaly_mode == "heatwave":
            temp_val = round(37.8 + random.uniform(0.5, 2.5), 1)
            hum_val = round(hum_val * 0.7, 1)
        elif anomaly_mode == "drought":
            moist_val = round(random.uniform(16.0, 22.0), 1)
        elif anomaly_mode == "cold":
            temp_val = round(random.uniform(10.5, 13.8), 1)
        elif anomaly_mode == "humidity_spike":
            hum_val = round(random.uniform(88.0, 94.0), 1)
        elif anomaly_mode == "acidic_soil":
            ph_val = round(random.uniform(4.5, 5.2), 2)
        elif anomaly_mode == "alkaline_soil":
            ph_val = round(random.uniform(7.8, 8.4), 2)
        elif anomaly_mode == "excess_moisture":
            moist_val = round(random.uniform(87.0, 92.0), 1)

        # Tailor metrics based on device primary responsibility if desired
        # While maintaining full compatibility with the master payload format
        payload = {
            "greenhouse_id": self.greenhouse_id,
            "device_id": device_id,
            "temperature": temp_val,
            "humidity": hum_val,
            "soil_moisture": moist_val,
            "light_intensity": lux_val,
            "soil_ph": ph_val,
            "ec": ec_val,
            "timestamp": now.isoformat()
        }

        # Simulate missing sensor data packet handling
        if simulate_missing_field:
            field_to_drop = random.choice(["light_intensity", "ec", "soil_ph"])
            payload[field_to_drop] = None

        return payload
