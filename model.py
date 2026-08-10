import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras import layers, Model
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import json
import os

# ─────────────────────────────────────────
# UPDATED: Now classifies 5 disaster types
# 0 = Normal
# 1 = Landslide Risk
# 2 = Flood Risk
# 3 = Earthquake        ← NEW
# 4 = Cyclone           ← NEW
#
# NEW INPUT STREAMS:
# + wind speed (km/h)
# + atmospheric pressure (hPa)
# ─────────────────────────────────────────

DISASTER_TYPES = {
    0: "Normal",
    1: "Landslide Risk",
    2: "Flood Risk",
    3: "Earthquake",
    4: "Cyclone"
}

def load_data():
    print("Loading sensor data...")
    df = pd.read_csv("sensor_data.csv")

    # Seismic: 10 time steps
    seismic_cols = [f"s{i}" for i in range(10)]
    X_seismic = df[seismic_cols].values.reshape(-1, 10, 1)

    # GSM: single value
    X_gsm = df[["gsm_delta"]].values

    # Rain + slope: two values
    X_rain = df[["rain", "slope"]].values

    # NEW: Wind + pressure: two values
    X_wind = df[["wind", "pressure"]].values

    y = df["label"].values

    idx = np.arange(len(y))
    train_idx, test_idx = train_test_split(
        idx, test_size=0.2,
        random_state=42, stratify=y
    )

    return (
        X_seismic[train_idx], X_gsm[train_idx],
        X_rain[train_idx],    X_wind[train_idx],
        y[train_idx],
        X_seismic[test_idx],  X_gsm[test_idx],
        X_rain[test_idx],     X_wind[test_idx],
        y[test_idx]
    )

def build_model():
    """
    Now has 4 input streams:
    1. Seismic  → LSTM (time series)
    2. GSM      → Dense
    3. Rain+slope → MLP
    4. Wind+pressure → MLP  ← NEW
       Critical for cyclone detection
    """

    # ── Stream 1: Seismic LSTM ──
    seismic_input = layers.Input(
        shape=(10, 1), name="seismic")
    s = layers.LSTM(32, name="seismic_lstm")(
        seismic_input)
    s = layers.Dense(16, activation="relu")(s)

    # ── Stream 2: GSM ──
    gsm_input = layers.Input(shape=(1,), name="gsm")
    g = layers.Dense(
        8, activation="relu", name="gsm_dense")(
        gsm_input)

    # ── Stream 3: Rain + slope ──
    rain_input = layers.Input(
        shape=(2,), name="rain_slope")
    r = layers.Dense(
        16, activation="relu", name="rain_mlp")(
        rain_input)
    r = layers.Dense(8, activation="relu")(r)

    # ── Stream 4: Wind + pressure (NEW) ──
    # This stream is essential for cyclone detection
    # Cyclone signature:
    #   wind > 90 km/h AND pressure < 970 hPa
    wind_input = layers.Input(
        shape=(2,), name="wind_pressure")
    w = layers.Dense(
        16, activation="relu",
        name="wind_mlp")(wind_input)
    w = layers.Dense(8, activation="relu")(w)

    # ── Fusion with attention (patent core) ──
    fused = layers.Concatenate(
        name="fusion_concat")([s, g, r, w])

    attention = layers.Dense(
        40, activation="tanh")(fused)
    attention = layers.Dense(
        40, activation="softmax",
        name="attention_weights")(attention)
    weighted = layers.Multiply()([fused, attention])

    x = layers.Dense(64, activation="relu")(weighted)
    x = layers.Dropout(0.3)(x)
    x = layers.Dense(32, activation="relu")(x)

    # Output: 5 classes now
    output = layers.Dense(
        5, activation="softmax",
        name="disaster_type")(x)

    model = Model(
        inputs=[seismic_input, gsm_input,
                rain_input, wind_input],
        outputs=output
    )

    model.compile(
        optimizer="adam",
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )

    return model

def train():
    (X_s_tr, X_g_tr, X_r_tr, X_w_tr, y_tr,
     X_s_te, X_g_te, X_r_te, X_w_te, y_te) = load_data()

    print("Building model...")
    model = build_model()
    model.summary()

    print("\nTraining started...")
    history = model.fit(
        {
            "seismic"       : X_s_tr,
            "gsm"           : X_g_tr,
            "rain_slope"    : X_r_tr,
            "wind_pressure" : X_w_tr
        },
        y_tr,
        epochs         = 40,
        batch_size     = 32,
        validation_split = 0.1,
        verbose        = 1
    )

    print("\nEvaluating on test data...")
    y_pred = np.argmax(model.predict(
        {
            "seismic"       : X_s_te,
            "gsm"           : X_g_te,
            "rain_slope"    : X_r_te,
            "wind_pressure" : X_w_te
        },
        verbose=0
    ), axis=1)

    print("\nClassification Report:")
    print(classification_report(
        y_te, y_pred,
        target_names=list(DISASTER_TYPES.values())
    ))

    model.save("fusion_model.keras")
    print("Model saved → fusion_model.keras")

    final_acc = round(
        float(history.history["val_accuracy"][-1]) * 100,
        1
    )
    with open("model_info.json", "w") as f:
        json.dump({
            "accuracy"      : final_acc,
            "disaster_types": list(DISASTER_TYPES.values()),
            "version"       : "2.0"
        }, f)
    print(f"Model accuracy: {final_acc}%")
    return model

def predict(seismic_list, gsm_delta,
            rain, slope,
            wind=10.0, pressure=1013.0):
    """
    Updated predict function.
    wind and pressure now required for
    accurate cyclone detection.
    Defaults to normal conditions if not provided.
    """
    model = tf.keras.models.load_model(
        "fusion_model.keras")

    s = np.array(seismic_list).reshape(1, 10, 1)
    g = np.array([[gsm_delta]])
    r = np.array([[rain, slope]])
    w = np.array([[wind, pressure]])

    probs = model.predict(
        {
            "seismic"       : s,
            "gsm"           : g,
            "rain_slope"    : r,
            "wind_pressure" : w
        },
        verbose=0
    )[0]

    disaster_idx = int(np.argmax(probs))
    confidence   = round(float(probs[disaster_idx]) * 100, 1)

    return {
        "type"      : DISASTER_TYPES[disaster_idx],
        "confidence": confidence,
        "alert"     : confidence > 80 and disaster_idx > 0,
        "all_probs" : {
            name: round(float(probs[i]) * 100, 1)
            for i, name in DISASTER_TYPES.items()
        }
    }

if __name__ == "__main__":
    if not os.path.exists("sensor_data.csv"):
        print("Run simulator.py first.")
    else:
        model = train()

        print("\nTest 1 — Earthquake reading...")
        r1 = predict(
            seismic_list = [0.1, 0.1, 0.2, 1.8,
                            1.5, 1.1, 0.8, 0.5,
                            0.3, 0.2],
            gsm_delta    = 0.55,
            rain         = 8.0,
            slope        = 0.4,
            wind         = 15.0,
            pressure     = 1010.0
        )
        print(f"Result: {r1}")

        print("\nTest 2 — Cyclone reading...")
        r2 = predict(
            seismic_list = [0.15, 0.12, 0.18,
                            0.14, 0.16, 0.13,
                            0.17, 0.15, 0.14, 0.16],
            gsm_delta    = 0.22,
            rain         = 165.0,
            slope        = 0.15,
            wind         = 185.0,
            pressure     = 932.0
        )
        print(f"Result: {r2}")

        print("\nTest 3 — Landslide reading...")
        r3 = predict(
            seismic_list = [0.9, 0.85, 1.1, 0.95,
                            0.88, 0.76, 0.91, 1.0,
                            0.87, 0.93],
            gsm_delta    = 0.35,
            rain         = 72.0,
            slope        = 0.78,
            wind         = 20.0,
            pressure     = 1005.0
        )
        print(f"Result: {r3}")