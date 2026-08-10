import numpy as np
import sqlite3
from datetime import datetime, timedelta
from database import get_recent_readings, init_db

# ─────────────────────────────────────────
# WHAT THIS FILE DOES:
# Reads recent sensor history from the
# database and predicts disaster risk for
# the next 6, 12, and 24 hours.
#
# This is the "future forecasting" feature.
#
# How it works:
# 1. Gets last 24h of readings from DB
# 2. Calculates trend for each sensor stream
# 3. Projects trend forward in time
# 4. Returns risk % per disaster type
#    for each forecast window
# ─────────────────────────────────────────

DISASTER_TYPES = [
    "Normal", "Landslide Risk",
    "Flood Risk", "Earthquake", "Cyclone"
]

def _trend(values):
    """
    Calculate the trend direction of a list
    of values using linear regression.
    Returns slope — positive means rising,
    negative means falling.
    """
    if len(values) < 2:
        return 0.0
    x = np.arange(len(values), dtype=float)
    y = np.array(values, dtype=float)
    if np.std(y) == 0:
        return 0.0
    slope = np.polyfit(x, y, 1)[0]
    return float(slope)

def _normalize(val, min_val, max_val):
    """Normalize a value to 0-1 range."""
    if max_val == min_val:
        return 0.0
    return max(0, min(1,
        (val - min_val) / (max_val - min_val)))

def forecast(zone_id=None, hours_ahead=[6, 12, 24]):
    """
    Main forecast function.

    Parameters:
    - zone_id: filter by zone (None = all zones)
    - hours_ahead: list of forecast windows

    Returns:
    - dict with forecast for each window
    """
    # Get last 24 hours of readings
    rows = get_recent_readings(hours=24,
                               zone_id=zone_id)

    if len(rows) < 3:
        # Not enough data — return neutral forecast
        return {
            h: {
                "Landslide Risk": 15.0,
                "Flood Risk"    : 10.0,
                "Earthquake"    : 8.0,
                "Cyclone"       : 5.0,
                "Normal"        : 62.0,
                "confidence"    : "Low",
                "data_points"   : len(rows),
                "note": "Insufficient data — "
                        "run more scans to improve forecast"
            }
            for h in hours_ahead
        }

    # Extract sensor streams from rows
    # Row columns:
    # 0=id, 1=timestamp, 2=zone_id, 3=zone_name,
    # 4=disaster_type, 5=confidence, 6=is_alert,
    # 7=rain, 8=slope, 9=wind, 10=pressure,
    # 11=seismic_avg, 12=gsm_delta, 13=severity,
    # 14=packet

    rain_vals     = [r[7]  for r in rows]
    wind_vals     = [r[9]  for r in rows]
    pressure_vals = [r[10] for r in rows]
    seismic_vals  = [r[11] for r in rows]
    gsm_vals      = [r[12] for r in rows]

    # Current average values
    avg_rain     = np.mean(rain_vals)
    avg_wind     = np.mean(wind_vals)
    avg_pressure = np.mean(pressure_vals)
    avg_seismic  = np.mean(seismic_vals)
    avg_gsm      = np.mean(gsm_vals)

    # Trend per hour for each sensor
    rain_trend     = _trend(rain_vals)
    wind_trend     = _trend(wind_vals)
    pressure_trend = _trend(pressure_vals)
    seismic_trend  = _trend(seismic_vals)

    # Count recent alert types
    recent_types = [r[4] for r in rows]
    type_counts  = {t: recent_types.count(t)
                    for t in DISASTER_TYPES}

    results = {}

    for h in hours_ahead:
        # Project sensor values forward by h hours
        proj_rain     = max(0, avg_rain
                            + rain_trend * h)
        proj_wind     = max(0, avg_wind
                            + wind_trend * h)
        proj_pressure = max(850, avg_pressure
                            + pressure_trend * h)
        proj_seismic  = max(0, avg_seismic
                            + seismic_trend * h)

        # ── Rule-based risk scoring ──
        # Each disaster type has specific
        # sensor thresholds

        # Landslide: high rain + steep slope
        # + elevated seismic
        landslide_risk = (
            _normalize(proj_rain, 0, 130)     * 0.40
            + _normalize(proj_seismic, 0, 1.5) * 0.35
            + _normalize(avg_gsm, 0, 0.5)      * 0.25
        ) * 100

        # Flood: very high rain + flat terrain
        flood_risk = (
            _normalize(proj_rain, 0, 200)     * 0.60
            + _normalize(proj_wind, 0, 60)    * 0.20
            + (1 - _normalize(avg_gsm, 0, 0.5)) * 0.20
        ) * 100

        # Earthquake: seismic spike + GSM shift
        earthquake_risk = (
            _normalize(proj_seismic, 0, 2.0)  * 0.55
            + _normalize(avg_gsm, 0, 0.7)     * 0.45
        ) * 100

        # Cyclone: very high wind + low pressure
        cyclone_risk = (
            _normalize(proj_wind, 0, 250)              * 0.50
            + _normalize(1013 - proj_pressure, 0, 163) * 0.50
        ) * 100

        # Boost risk if same type seen recently
        boost = len(rows) * 0.5
        if type_counts.get("Landslide Risk", 0) > 2:
            landslide_risk = min(95,
                landslide_risk + boost)
        if type_counts.get("Flood Risk", 0) > 2:
            flood_risk = min(95,
                flood_risk + boost)
        if type_counts.get("Earthquake", 0) > 1:
            earthquake_risk = min(95,
                earthquake_risk + boost)
        if type_counts.get("Cyclone", 0) > 1:
            cyclone_risk = min(95,
                cyclone_risk + boost)

        # Decay risk over longer windows
        # (further = less certain)
        decay = 1.0 - (h / 48.0)
        landslide_risk  *= decay
        flood_risk      *= decay
        earthquake_risk *= decay
        cyclone_risk    *= decay

        # Round all values
        lr = round(landslide_risk,  1)
        fr = round(flood_risk,      1)
        er = round(earthquake_risk, 1)
        cr = round(cyclone_risk,    1)

        # Normal = whatever is left
        max_risk = max(lr, fr, er, cr)
        nr = round(max(0, 100 - max_risk * 1.5), 1)

        # Forecast confidence based on data volume
        if len(rows) >= 20:
            conf = "High"
        elif len(rows) >= 10:
            conf = "Medium"
        else:
            conf = "Low"

        results[h] = {
            "Landslide Risk": lr,
            "Flood Risk"    : fr,
            "Earthquake"    : er,
            "Cyclone"       : cr,
            "Normal"        : nr,
            "confidence"    : conf,
            "data_points"   : len(rows),
            "projected": {
                "rain"    : round(proj_rain, 1),
                "wind"    : round(proj_wind, 1),
                "pressure": round(proj_pressure, 1),
                "seismic" : round(proj_seismic, 3),
            },
            "note": (
                f"Based on {len(rows)} readings "
                f"from last 24h"
            )
        }

    return results

def get_forecast_label(risk_pct):
    """Convert risk % to label and color."""
    if risk_pct >= 70:
        return "HIGH",    "#F85149"
    elif risk_pct >= 40:
        return "MEDIUM",  "#F0883E"
    elif risk_pct >= 20:
        return "LOW",     "#F0C060"
    else:
        return "MINIMAL", "#3FB950"

if __name__ == "__main__":
    init_db()
    print("Running forecast test...")
    forecast_result = forecast(zone_id=None)
    for h, data in forecast_result.items():
        print(f"\n--- {h}h forecast ---")
        for k, v in data.items():
            print(f"  {k}: {v}")