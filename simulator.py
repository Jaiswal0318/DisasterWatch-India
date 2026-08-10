import numpy as np
import pandas as pd
import random
import time

# ─────────────────────────────────────────
# UPDATED: Now supports 5 disaster types
# 0 = Normal
# 1 = Landslide Risk
# 2 = Flood Risk
# 3 = Earthquake        ← NEW
# 4 = Cyclone / Storm   ← NEW
# ─────────────────────────────────────────

DISASTER_TYPES = {
    0: "Normal",
    1: "Landslide Risk",
    2: "Flood Risk",
    3: "Earthquake",
    4: "Cyclone"
}

def simulate_seismic(scenario):
    """
    Seismic readings differ significantly
    between landslide and earthquake.
    Earthquake = sharp spike then decay
    Landslide  = sustained high vibration
    """
    if scenario == 0:   # normal
        return np.random.normal(0.1, 0.05, 10).tolist()
    elif scenario == 1: # landslide — sustained
        return np.random.normal(0.85, 0.2, 10).tolist()
    elif scenario == 2: # flood — low seismic
        return np.random.normal(0.2, 0.07, 10).tolist()
    elif scenario == 3: # earthquake — spike + decay
        base = [0.1] * 10
        spike_start = random.randint(1, 4)
        for i in range(spike_start, 10):
            decay = max(0, 1.8 - (i - spike_start) * 0.25)
            base[i] = decay + random.uniform(-0.1, 0.1)
        return base
    else:               # cyclone — low seismic, high wind
        return np.random.normal(0.15, 0.06, 10).tolist()

def simulate_gsm(scenario):
    if scenario == 0:
        return round(random.uniform(0.0, 0.05), 4)
    elif scenario == 1: # landslide — high shift
        return round(random.uniform(0.25, 0.45), 4)
    elif scenario == 2: # flood — medium shift
        return round(random.uniform(0.08, 0.18), 4)
    elif scenario == 3: # earthquake — very high shift
        return round(random.uniform(0.40, 0.65), 4)
    else:               # cyclone — medium (tower sway)
        return round(random.uniform(0.15, 0.30), 4)

def simulate_rain_slope(scenario):
    if scenario == 0:
        rain  = round(random.uniform(0, 20), 2)
        slope = round(random.uniform(0.1, 0.9), 2)
    elif scenario == 1: # landslide
        rain  = round(random.uniform(45, 90), 2)
        slope = round(random.uniform(0.6, 0.95), 2)
    elif scenario == 2: # flood
        rain  = round(random.uniform(70, 130), 2)
        slope = round(random.uniform(0.1, 0.4), 2)
    elif scenario == 3: # earthquake — dry, any slope
        rain  = round(random.uniform(0, 15), 2)
        slope = round(random.uniform(0.1, 0.9), 2)
    else:               # cyclone — heavy rain, flat coast
        rain  = round(random.uniform(80, 200), 2)
        slope = round(random.uniform(0.05, 0.3), 2)
    return rain, slope

def simulate_wind(scenario):
    """
    NEW: Wind speed (km/h)
    Critical for cyclone detection.
    Normal = calm, Cyclone = extreme
    """
    if scenario == 0:
        return round(random.uniform(5, 25), 1)
    elif scenario == 1: # landslide
        return round(random.uniform(10, 40), 1)
    elif scenario == 2: # flood
        return round(random.uniform(20, 60), 1)
    elif scenario == 3: # earthquake
        return round(random.uniform(5, 30), 1)
    else:               # cyclone — very high
        return round(random.uniform(90, 250), 1)

def simulate_pressure(scenario):
    """
    NEW: Atmospheric pressure (hPa)
    Cyclone = very low pressure
    Normal  = around 1013 hPa
    """
    if scenario == 0:
        return round(random.uniform(1005, 1020), 1)
    elif scenario == 1:
        return round(random.uniform(995, 1010), 1)
    elif scenario == 2:
        return round(random.uniform(990, 1008), 1)
    elif scenario == 3: # earthquake — no pressure change
        return round(random.uniform(1005, 1018), 1)
    else:               # cyclone — very low
        return round(random.uniform(880, 970), 1)

def generate_single_reading(scenario=None):
    if scenario is None:
        # 55% normal, 18% landslide, 12% flood,
        # 8% earthquake, 7% cyclone
        scenario = random.choices(
            [0, 1, 2, 3, 4],
            weights=[55, 18, 12, 8, 7]
        )[0]

    seismic        = simulate_seismic(scenario)
    gsm_delta      = simulate_gsm(scenario)
    rain, slope    = simulate_rain_slope(scenario)
    wind           = simulate_wind(scenario)
    pressure       = simulate_pressure(scenario)

    return {
        "seismic"   : seismic,
        "gsm_delta" : gsm_delta,
        "rain"      : rain,
        "slope"     : slope,
        "wind"      : wind,       # NEW
        "pressure"  : pressure,   # NEW
        "label"     : scenario,
        "label_name": DISASTER_TYPES[scenario]
    }

def generate_dataset(n=3000):
    """
    Generate n rows of training data.
    Now has 6 input features instead of 4.
    """
    records = []
    for _ in range(n):
        reading = generate_single_reading()
        row = {f"s{i}": reading["seismic"][i]
               for i in range(10)}
        row["gsm_delta"] = reading["gsm_delta"]
        row["rain"]      = reading["rain"]
        row["slope"]     = reading["slope"]
        row["wind"]      = reading["wind"]
        row["pressure"]  = reading["pressure"]
        row["label"]     = reading["label"]
        row["label_name"]= reading["label_name"]
        records.append(row)

    df = pd.DataFrame(records)
    df.to_csv("sensor_data.csv", index=False)
    print(f"Dataset saved → sensor_data.csv ({n} rows)")
    print(f"\nDisaster type distribution:")
    print(df["label_name"].value_counts())
    return df

def live_stream(interval_seconds=1):
    print("Live sensor stream started (Ctrl+C to stop)...\n")
    try:
        while True:
            reading = generate_single_reading()
            print(
                f"[{reading['label_name']:15}] "
                f"Seismic={round(reading['seismic'][0],3)} "
                f"GSM={reading['gsm_delta']} "
                f"Rain={reading['rain']}mm "
                f"Wind={reading['wind']}km/h "
                f"Pressure={reading['pressure']}hPa"
            )
            time.sleep(interval_seconds)
    except KeyboardInterrupt:
        print("\nStream stopped.")

if __name__ == "__main__":
    print("Generating updated training dataset...")
    df = generate_dataset(3000)
    print("\nSample rows:")
    print(df.head())