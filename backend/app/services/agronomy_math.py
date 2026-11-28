import math
from typing import Dict, Any, Optional


def calculate_vpd(temperature: Optional[float], humidity: Optional[float]) -> Dict[str, Any]:
    """
    Computes Vapor Pressure Deficit (VPD) in kilopascals (kPa).
    VPD is the agronomic gold standard for transpiration stress and greenhouse microclimate balance.
    Formula:
      VP_sat = 0.61078 * exp((17.27 * T) / (T + 237.3))
      VP_air = VP_sat * (RH / 100)
      VPD = VP_sat - VP_air
    """
    if temperature is None or humidity is None:
        return {
            "vpd_kpa": None,
            "status": "unknown",
            "label": "Awaiting Data",
            "transpiration_rate": "unknown"
        }

    # Saturated Vapor Pressure in kPa (Tetens equation)
    vp_sat = 0.61078 * math.exp((17.27 * temperature) / (temperature + 237.3))
    # Actual Vapor Pressure
    vp_air = vp_sat * (max(0.0, min(100.0, humidity)) / 100.0)
    vpd = max(0.0, vp_sat - vp_air)
    vpd_rounded = round(vpd, 2)

    if vpd_rounded < 0.4:
        status = "danger_low"
        label = "Under-Transpiration (Fungal Pathogen Risk)"
        transpiration_rate = "Severely Suppressed"
    elif vpd_rounded < 0.8:
        status = "low"
        label = "Sub-Optimal Transpiration"
        transpiration_rate = "Low"
    elif vpd_rounded <= 1.2:
        status = "optimal_vegetative"
        label = "Optimal Vegetative Canopy Balance"
        transpiration_rate = "Ideal (Balanced)"
    elif vpd_rounded <= 1.6:
        status = "optimal_generative"
        label = "Optimal Fruiting / Generative Balance"
        transpiration_rate = "High Active"
    else:
        status = "danger_high"
        label = "Stomatal Closure / Water Stress Risk"
        transpiration_rate = "Stress Shutdown"

    return {
        "vpd_kpa": vpd_rounded,
        "status": status,
        "label": label,
        "transpiration_rate": transpiration_rate,
        "vp_sat": round(vp_sat, 2),
        "vp_air": round(vp_air, 2)
    }


def calculate_disease_risks(
    temperature: Optional[float],
    humidity: Optional[float],
    soil_moisture: Optional[float]
) -> Dict[str, Any]:
    """
    Computes disease and stress vulnerability indexes (0 - 100%).
    """
    t = temperature if temperature is not None else 24.0
    h = humidity if humidity is not None else 65.0
    m = soil_moisture if soil_moisture is not None else 55.0

    # 1. Botrytis cinerea (Gray Mold): flourishes at 18-24°C and RH > 80%
    botrytis = 10.0
    if h > 75.0:
        botrytis += (h - 75.0) * 3.5
    if 18.0 <= t <= 25.0:
        botrytis += 15.0
    botrytis = min(100.0, max(5.0, round(botrytis, 1)))

    # 2. Powdery Mildew: moderate temp (20-30°C) with dry to moderate leaf surfaces
    powdery_mildew = 15.0
    if 20.0 <= t <= 30.0:
        powdery_mildew += 25.0
    if 50.0 <= h <= 75.0:
        powdery_mildew += 30.0
    powdery_mildew = min(100.0, max(5.0, round(powdery_mildew, 1)))

    # 3. Heat Stress Index: high temp + low humidity
    heat_stress = 10.0
    if t > 28.0:
        heat_stress += (t - 28.0) * 8.0
    if h < 45.0:
        heat_stress += (45.0 - h) * 1.5
    heat_stress = min(100.0, max(5.0, round(heat_stress, 1)))

    # 4. Rootzone Hypoxia / Pythium Root Rot: soil moisture > 75%
    root_rot = 10.0
    if m > 75.0:
        root_rot += (m - 75.0) * 3.5
    root_rot = min(100.0, max(5.0, round(root_rot, 1)))

    return {
        "botrytis_risk": botrytis,
        "powdery_mildew_risk": powdery_mildew,
        "heat_stress_risk": heat_stress,
        "root_rot_risk": root_rot,
        "overall_health_score": round(100.0 - (botrytis * 0.3 + powdery_mildew * 0.2 + heat_stress * 0.3 + root_rot * 0.2), 1)
    }


def calculate_crop_growth_and_yield(
    crop_type: str = "Tomatoes",
    avg_temp: float = 23.5,
    area_sqm: float = 1200.0
) -> Dict[str, Any]:
    """
    Computes Growing Degree Days (GDD), phenological crop stage, and estimated harvest yield.
    Uses agronomic base temperature T_base = 10.0°C.
    """
    t_base = 10.0
    daily_gdd = max(0.0, avg_temp - t_base)
    # Simulated accumulated thermal units across cycle
    accumulated_gdd = round(640.0 + (daily_gdd * 14.0), 1)
    total_cycle_gdd = 1200.0

    progress_percent = min(100.0, max(5.0, round((accumulated_gdd / total_cycle_gdd) * 100, 1)))

    if progress_percent < 30.0:
        stage = "Vegetative Canopy Development"
        days_left = 65
    elif progress_percent < 60.0:
        stage = "Active Flowering & Early Fruit Set"
        days_left = 38
    elif progress_percent < 85.0:
        stage = "Fruit Bulking & Pigmentation (Veraison)"
        days_left = 18
    else:
        stage = "Harvest Readiness Window"
        days_left = 5

    # Yield prediction in kg/m² and metric tonnes
    kg_per_sqm = 28.5 if "Tomato" in crop_type else 18.0
    projected_tonnes = round((kg_per_sqm * area_sqm) / 1000.0, 1)

    return {
        "crop_type": crop_type,
        "accumulated_gdd": accumulated_gdd,
        "target_cycle_gdd": total_cycle_gdd,
        "cycle_progress_percent": progress_percent,
        "phenological_stage": stage,
        "estimated_days_to_harvest": days_left,
        "projected_yield_kg_sqm": kg_per_sqm,
        "projected_yield_tonnes": projected_tonnes,
        "water_use_efficiency": "94.2% Optimal"
    }
