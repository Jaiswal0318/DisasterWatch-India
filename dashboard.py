import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
from streamlit_autorefresh import st_autorefresh
import time
import json
import random
from datetime import datetime

from simulator import generate_single_reading, DISASTER_TYPES
from model import predict
from compression import compress_from_prediction

# ─────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────
st.set_page_config(
    page_title="DisasterWatch India — War Room",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st_autorefresh(interval=5000, limit=None, key="clock")

# ─────────────────────────────────────────
# CSS
# ─────────────────────────────────────────
st.markdown("""
<style>
* { box-sizing: border-box; }
.block-container { padding: 1rem 1.5rem !important; max-width: 100% !important; }
.dw-header { display:flex; align-items:center; justify-content:space-between;
             padding:12px 20px; background:#0F1420; border:1px solid #1E2535;
             border-radius:12px; margin-bottom:16px; }
.dw-logo { font-size:20px; font-weight:700; color:#F0F6FC; letter-spacing:-.3px; }
.dw-logo span { color:#F85149; }
.dw-sub { font-size:11px; color:#5A6478; margin-top:2px; }
.dw-clock { font-size:26px; font-weight:300; color:#F0F6FC;
            letter-spacing:2px; font-variant-numeric:tabular-nums; }
.dw-date { font-size:11px; color:#5A6478; text-align:center; margin-top:2px; }
.pill { padding:5px 14px; border-radius:20px; font-size:12px;
        font-weight:500; display:inline-block; }
.pill-ok   { background:#0A1A10; color:#3FB950; border:1px solid #0F3D1E; }
.pill-warn { background:#2D1B00; color:#F0883E; border:1px solid #9E6A03; }
.pill-crit { background:#1A0A0A; color:#F85149; border:1px solid #4A1515; }
.metric { background:#0F1420; border:1px solid #1E2535; border-radius:10px;
          padding:14px 18px; text-align:center; }
.metric-lbl { font-size:10px; color:#5A6478; text-transform:uppercase;
              letter-spacing:.08em; margin-bottom:6px; }
.metric-val { font-size:26px; font-weight:600; line-height:1; }
.metric-val.blue { color:#58A6FF; }
.metric-val.green { color:#3FB950; }
.metric-val.red { color:#F85149; }
.metric-val.orange { color:#F0883E; }
.metric-val.purple { color:#A5A3FF; }
.sec-title { font-size:10px; font-weight:600; color:#5A6478;
             text-transform:uppercase; letter-spacing:.08em;
             margin-bottom:10px; display:flex; align-items:center; gap:6px; }
.dot { width:7px; height:7px; border-radius:50%; display:inline-block;
       animation:blink 1.5s ease-in-out infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.2} }
.alert-row { display:flex; align-items:flex-start; gap:10px;
             padding:10px 12px; border-radius:8px; margin-bottom:7px;
             border:1px solid transparent; }
.alert-row.crit { background:#1A0A0A; border-color:#4A1515; }
.alert-row.warn { background:#1A1000; border-color:#6A4500; }
.alert-row.info { background:#0A0F1A; border-color:#1A3A5C; }
.alert-row.purp { background:#0D0D1A; border-color:#2A2560; }
.alert-row.norm { background:#0A1A10; border-color:#0F3D1E; }
.alert-ico { width:30px; height:30px; border-radius:6px;
             display:flex; align-items:center; justify-content:center;
             font-size:13px; font-weight:700; flex-shrink:0; }
.alert-ico.crit { background:#2D0F0F; color:#F85149; }
.alert-ico.warn { background:#2D1B00; color:#F0883E; }
.alert-ico.info { background:#0A1E35; color:#58A6FF; }
.alert-ico.purp { background:#1A1A2E; color:#A5A3FF; }
.alert-ico.norm { background:#0D2818; color:#3FB950; }
.alert-title { font-size:13px; font-weight:600; color:#F0F6FC; }
.alert-sub { font-size:11px; color:#5A6478; line-height:1.5; margin-top:2px; }
.alert-time { font-size:10px; color:#3A4558; white-space:nowrap; }
.pkt { background:#07090F; border:1px solid #2A2560; border-radius:8px;
       padding:12px 14px; font-family:monospace; }
.pkt-row { display:flex; justify-content:space-between;
           align-items:center; margin-bottom:5px; }
.pkt-row:last-child { margin-bottom:0; }
.pkt-k { font-size:10px; color:#534AB7; text-transform:uppercase; }
.pkt-v { font-size:11px; color:#A5A3FF; }
.pkt-v.g { color:#3FB950; }
.conf-row { display:flex; justify-content:space-between;
            margin-bottom:5px; font-size:12px; }
.conf-bar { height:5px; background:#1E2535; border-radius:3px;
            overflow:hidden; margin-bottom:10px; }
.conf-fill { height:100%; border-radius:3px; transition:width .4s; }
.tower-row { display:flex; align-items:center; gap:8px;
             padding:7px 0; border-bottom:1px solid #1E2535; }
.tower-row:last-child { border-bottom:none; }
.tdot { width:8px; height:8px; border-radius:50%; flex-shrink:0; }
.tname { flex:1; font-size:12px; color:#C9D1D9; }
.tstatus { font-size:11px; font-weight:500; }
.flash-card { background:#1A0A0A; border:1px solid #F85149;
              border-radius:10px; padding:14px 16px; margin-bottom:8px; }
.flash-card.yellow { background:#1A1000; border-color:#F0883E; }
.flash-card.green  { background:#0A1A10; border-color:#3FB950; }
.relay-box { background:#07090F; border:1px solid #DA3633;
             border-radius:10px; padding:14px; margin-top:8px; }
.relay-grid { display:grid; grid-template-columns:1fr 1fr 1fr;
              gap:8px; margin-bottom:12px; }
.relay-card { background:#0F1420; border:1px solid #1E2535;
              border-radius:8px; padding:10px; text-align:center; }
.relay-lbl { font-size:10px; color:#5A6478; margin-bottom:4px; }
.relay-val { font-size:16px; font-weight:600; }
.info-box { background:#0F1420; border:1px solid #1E2535;
            border-radius:8px; padding:12px; font-size:11px;
            color:#5A6478; line-height:1.8; }
.info-box b { color:#C9D1D9; }
#MainMenu { visibility:hidden; } footer { visibility:hidden; }
header { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────
DISASTER_COLORS = {
    "Normal"        : ("#3FB950", "norm"),
    "Landslide Risk": ("#F85149", "crit"),
    "Flood Risk"    : ("#58A6FF", "info"),
    "Earthquake"    : ("#F0883E", "warn"),
    "Cyclone"       : ("#A5A3FF", "purp"),
}

ZONE_COORDS = {
    0:  (30.4164, 79.9374, "Chamoli, Uttarakhand"),
    1:  (29.5820, 80.2180, "Pithoragarh, Uttarakhand"),
    2:  (30.7268, 78.4354, "Uttarkashi, Uttarakhand"),
    3:  (30.2846, 78.9826, "Rudraprayag, Uttarakhand"),
    4:  (30.3928, 78.4803, "Tehri, Uttarakhand"),
    5:  (31.1048, 77.1734, "Shimla, Himachal Pradesh"),
    6:  (31.9580, 77.1110, "Kullu, Himachal Pradesh"),
    7:  (31.7083, 76.9320, "Mandi, Himachal Pradesh"),
    8:  (32.0998, 76.2691, "Kangra, Himachal Pradesh"),
    9:  (34.0837, 74.7973, "Srinagar, J&K"),
    10: (33.7311, 75.1487, "Anantnag, J&K"),
    11: (27.3314, 88.6138, "Gangtok, Sikkim"),
    12: (27.0410, 88.2663, "Darjeeling, West Bengal"),
    13: (24.8170, 93.9368, "Imphal, Manipur"),
    14: (23.7271, 92.7176, "Aizawl, Mizoram"),
    15: (25.6751, 94.1086, "Kohima, Nagaland"),
    16: (27.0844, 93.6053, "Itanagar, Arunachal Pradesh"),
    17: (25.5788, 91.8933, "Shillong, Meghalaya"),
    18: (26.1445, 91.7362, "Guwahati, Assam"),
    19: (27.4728, 94.9120, "Dibrugarh, Assam"),
    20: (11.6854, 76.1320, "Wayanad, Kerala"),
    21: (9.8500,  77.1000, "Idukki, Kerala"),
    22: (12.3375, 75.8069, "Kodagu, Karnataka"),
    23: (11.4102, 76.6950, "Nilgiris, Tamil Nadu"),
    24: (10.0889, 77.0595, "Munnar, Kerala"),
    25: (18.5204, 73.8567, "Pune, Maharashtra"),
    26: (17.6805, 74.0183, "Satara, Maharashtra"),
    27: (16.7050, 74.2433, "Kolhapur, Maharashtra"),
    28: (19.9975, 73.7898, "Nashik, Maharashtra"),
    29: (18.5158, 73.1298, "Raigad, Maharashtra"),
    30: (25.5941, 85.1376, "Patna, Bihar"),
    31: (26.1542, 85.9000, "Darbhanga, Bihar"),
    32: (26.1209, 85.3647, "Muzaffarpur, Bihar"),
    33: (25.8700, 85.7800, "Samastipur, Bihar"),
    34: (25.3176, 82.9739, "Varanasi, UP"),
    35: (25.4358, 81.8463, "Prayagraj, UP"),
    36: (26.8467, 80.9462, "Lucknow, UP"),
    37: (26.7606, 83.3732, "Gorakhpur, UP"),
    38: (27.1767, 78.0081, "Agra, UP"),
    39: (27.4924, 77.6737, "Mathura, UP"),
    40: (20.2961, 85.8245, "Bhubaneswar, Odisha"),
    41: (20.4625, 85.8830, "Cuttack, Odisha"),
    42: (19.8135, 85.8312, "Puri, Odisha"),
    43: (19.3150, 84.7941, "Berhampur, Odisha"),
    44: (17.6868, 83.2185, "Visakhapatnam, AP"),
    45: (16.5062, 80.6480, "Vijayawada, AP"),
    46: (16.3067, 80.4365, "Guntur, AP"),
    47: (15.8281, 78.0373, "Kurnool, AP"),
    48: (13.0827, 80.2707, "Chennai, Tamil Nadu"),
    49: (9.9252,  78.1198, "Madurai, Tamil Nadu"),
}

ZONE_NEIGHBOURS = {
    0:[2,3,4], 1:[0,3,2], 2:[0,4,3], 3:[0,2,4], 4:[2,3,0],
    5:[6,7,8], 6:[5,7,8], 7:[5,6,8], 8:[5,6,7],
    9:[10,8,7], 10:[9,8,7],
    11:[12,16,17], 12:[11,17,18], 13:[14,15,16],
    14:[13,15,17], 15:[13,14,16], 16:[15,13,11],
    17:[12,18,11], 18:[17,19,12], 19:[18,16,15],
    20:[21,24,22], 21:[20,24,23], 22:[20,23,25],
    23:[21,22,24], 24:[20,21,23],
    25:[26,27,28], 26:[25,27,29], 27:[25,26,29],
    28:[25,26,29], 29:[25,26,27],
    30:[31,32,33], 31:[30,32,33], 32:[30,31,33], 33:[30,31,32],
    34:[35,36,37], 35:[34,36,37], 36:[34,35,37], 37:[34,35,36],
    38:[39,36,35], 39:[38,36,35],
    40:[41,42,43], 41:[40,42,43], 42:[40,41,43], 43:[40,41,42],
    44:[45,46,47], 45:[44,46,47], 46:[44,45,47], 47:[44,45,46],
    48:[49,46,45], 49:[48,46,45],
}

ZONE_POPULATION = {
    0:391605, 1:485993, 2:295704, 3:236857, 4:618931,
    5:814010, 6:437903, 7:999518, 8:1507223, 9:1236829,
    10:1069749, 11:610577, 12:1846823, 13:2855794, 14:1091014,
    15:1980602, 16:1382611, 17:2966889, 18:956690, 19:1327929,
    20:817420, 21:1107453, 22:554762, 23:735394, 24:250000,
    25:3124458, 26:3003741, 27:3876001, 28:6107187, 29:2634200,
    30:5838465, 31:3937385, 32:3743836, 33:3904713, 34:3676841,
    35:5954391, 36:4589838, 37:4440895, 38:1585704, 39:441894,
    40:837737, 41:2612077, 42:1497659, 43:948217, 44:2035922,
    45:1048240, 46:743404, 47:973531, 48:7088000, 49:1462420,
}

LORA_NODES = {
    zid: [
        f"LoRa-{ZONE_COORDS[zid][2].split(',')[0][:4].upper()}-L1",
        f"LoRa-{ZONE_COORDS[zid][2].split(',')[0][:4].upper()}-L2",
    ] for zid in ZONE_COORDS
}

# ─────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────
defaults = {
    "alert_log"      : [],
    "seismic_history": [],
    "total_packets"  : 0,
    "active_alerts"  : 0,
    "auto_refresh"   : False,
    "refresh_speed"  : 3,
    "selected_zone"  : 0,
    "flash_news"     : [],
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────
def get_severity(confidence, disaster_type):
    if disaster_type == "Normal": return "Low", "norm"
    if confidence >= 90: return "Critical", "crit"
    if confidence >= 75: return "High",     "warn"
    if confidence >= 50: return "Medium",   "warn"
    return "Low", "norm"

def get_zone_level(disaster_type, confidence):
    """RED / YELLOW / GREEN zone classification"""
    if disaster_type == "Normal": return "GREEN", "#3FB950"
    if confidence >= 85: return "RED",    "#F85149"
    if confidence >= 60: return "YELLOW", "#F0883E"
    return "GREEN", "#3FB950"

def run_scan(zone_id):
    reading = generate_single_reading()
    result  = predict(
        seismic_list = reading["seismic"],
        gsm_delta    = reading["gsm_delta"],
        rain         = reading["rain"],
        slope        = reading["slope"],
        wind         = reading["wind"],
        pressure     = reading["pressure"]
    )
    encoded, bits, info = compress_from_prediction(
        result, zone_id=zone_id, evacuation=1
    )
    st.session_state.total_packets += 1
    st.session_state.seismic_history.append(
        round(reading["seismic"][0], 3)
    )
    if len(st.session_state.seismic_history) > 40:
        st.session_state.seismic_history.pop(0)

    color, css_class  = DISASTER_COLORS.get(
        result["type"], ("#3FB950", "norm"))
    severity, sev_css = get_severity(
        result["confidence"], result["type"])
    zone_level, zone_color = get_zone_level(
        result["type"], result["confidence"])

    entry = {
        "time"      : datetime.now().strftime("%H:%M:%S"),
        "type"      : result["type"],
        "confidence": result["confidence"],
        "severity"  : severity,
        "css"       : css_class,
        "color"     : color,
        "alert"     : result["alert"],
        "packet"    : info["encoded_bytes"],
        "bits"      : info["bit_layout"],
        "zone"      : info["zone"],
        "probs"     : result["all_probs"],
        "rain"      : reading["rain"],
        "slope"     : reading["slope"],
        "wind"      : reading["wind"],
        "pressure"  : reading["pressure"],
        "zone_level": zone_level,
        "zone_color": zone_color,
    }
    st.session_state.alert_log.insert(0, entry)
    if len(st.session_state.alert_log) > 30:
        st.session_state.alert_log.pop()

    # Add to flash news if it is an alert
    if result["alert"]:
        flash = {
            "time"       : entry["time"],
            "headline"   : f"{result['type']} — {ZONE_COORDS[zone_id][2]}",
            "confidence" : result["confidence"],
            "level"      : zone_level,
            "level_color": zone_color,
        }
        st.session_state.flash_news.insert(0, flash)
        if len(st.session_state.flash_news) > 10:
            st.session_state.flash_news.pop()

    st.session_state.active_alerts = sum(
        1 for a in st.session_state.alert_log if a["alert"]
    )
    return result, info, entry

def show_relay_panel(zone_id, disaster_type, confidence):
    neighbours   = ZONE_NEIGHBOURS.get(zone_id, [])
    lora_nodes   = LORA_NODES.get(zone_id, [])
    total_pop    = ZONE_POPULATION.get(zone_id, 0)
    for n in neighbours:
        total_pop += ZONE_POPULATION.get(n, 0)

    primary_time = round(random.uniform(0.8, 1.4), 1)
    relay_times  = [round(random.uniform(1.2, 2.1), 1)
                    for _ in neighbours]
    lora_times   = [round(random.uniform(1.8, 3.2), 1)
                    for _ in lora_nodes]
    total_time   = max(relay_times + lora_times
                       if relay_times else [primary_time])

    relay_rows = ""
    for i, n in enumerate(neighbours):
        relay_rows += (
            f"&nbsp;&nbsp;├── 📡 {ZONE_COORDS[n][2]}"
            f"&nbsp;&nbsp;✅ {relay_times[i]}s<br>"
        )
    for i, lora in enumerate(lora_nodes):
        relay_rows += (
            f"&nbsp;&nbsp;├── 📻 {lora}"
            f"&nbsp;&nbsp;✅ {lora_times[i]}s<br>"
        )

    st.markdown(f"""
<div class="relay-box">
  <div style="font-size:13px;font-weight:600;
      color:#F85149;margin-bottom:12px;">
    🚨 Redundant relay activated
  </div>
  <div class="relay-grid">
    <div class="relay-card">
      <div class="relay-lbl">Primary tower</div>
      <div class="relay-val" style="color:#F85149">✅ Sent</div>
      <div style="font-size:10px;color:#5A6478;margin-top:3px;">
          {primary_time}s</div>
    </div>
    <div class="relay-card">
      <div class="relay-lbl">Neighbour towers</div>
      <div class="relay-val" style="color:#3FB950">
          {len(neighbours)} relayed</div>
      <div style="font-size:10px;color:#5A6478;margin-top:3px;">
          avg {round(sum(relay_times)/max(len(relay_times),1),1)}s
      </div>
    </div>
    <div class="relay-card">
      <div class="relay-lbl">LoRa mesh nodes</div>
      <div class="relay-val" style="color:#A5A3FF">
          {len(lora_nodes)} active</div>
      <div style="font-size:10px;color:#5A6478;margin-top:3px;">
          avg {round(sum(lora_times)/max(len(lora_times),1),1)}s
      </div>
    </div>
  </div>
  <div style="font-family:monospace;font-size:11px;
      color:#5A6478;line-height:2.2;margin-bottom:12px;">
    📡 {ZONE_COORDS[zone_id][2]} (primary)
    &nbsp;&nbsp;✅ {primary_time}s<br>
    {relay_rows}
  </div>
  <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
    <div class="relay-card">
      <div class="relay-lbl">Population reached</div>
      <div class="relay-val" style="color:#3FB950;font-size:18px;">
          {total_pop:,}</div>
      <div style="font-size:10px;color:#5A6478;margin-top:3px;">
          {1+len(neighbours)} zones</div>
    </div>
    <div class="relay-card">
      <div class="relay-lbl">Total broadcast time</div>
      <div class="relay-val" style="color:#F85149;font-size:18px;">
          {total_time}s</div>
      <div style="font-size:10px;color:#5A6478;margin-top:3px;">
          even if primary fails</div>
    </div>
  </div>
  <div style="margin-top:10px;padding:10px;background:#0F1420;
      border-radius:6px;font-size:11px;color:#5A6478;
      border-left:3px solid #534AB7;">
    Even if the primary tower is destroyed by the
    {disaster_type.lower()}, the alert is already
    live on {len(neighbours)} towers and {len(lora_nodes)}
    LoRa nodes outside the danger zone.
  </div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────
now    = datetime.now()
active = st.session_state.active_alerts

if active > 0:
    pill = f'<span class="pill pill-crit">🔴 {active} Alert(s) Active</span>'
else:
    pill = '<span class="pill pill-ok">🟢 All Systems Normal</span>'

st.markdown(f"""
<div class="dw-header">
  <div>
    <div class="dw-logo">🛡️ Disaster<span>Watch</span> India</div>
    <div class="dw-sub">Hyper-Local Disaster Warning System
        &nbsp;|&nbsp; War Room &nbsp;|&nbsp; India</div>
  </div>
  <div style="text-align:center;">
    <div class="dw-clock">{now.strftime("%H:%M:%S")}</div>
    <div class="dw-date">{now.strftime("%A, %d %B %Y")}</div>
  </div>
  <div>{pill}</div>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# FLASH NEWS TICKER
# ─────────────────────────────────────────
if st.session_state.flash_news:
    latest_flash = st.session_state.flash_news[0]
    lc = latest_flash["level_color"]
    st.markdown(f"""
<div style="background:#0F1420;border:1px solid {lc};
    border-radius:8px;padding:10px 16px;margin-bottom:12px;
    display:flex;align-items:center;gap:12px;">
  <span style="background:{lc};color:#000;font-size:10px;
      font-weight:700;padding:3px 8px;border-radius:4px;
      flex-shrink:0;">
    {latest_flash['level']} ZONE
  </span>
  <span style="font-size:13px;font-weight:600;color:#F0F6FC;flex:1;">
    ⚡ FLASH NEWS &nbsp;|&nbsp; {latest_flash['headline']}
    &nbsp;|&nbsp; Confidence: {latest_flash['confidence']}%
  </span>
  <span style="font-size:11px;color:#5A6478;">
      {latest_flash['time']}</span>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# METRICS
# ─────────────────────────────────────────
try:
    with open("model_info.json") as f:
        acc = json.load(f).get("accuracy", "N/A")
except:
    acc = "N/A"

c1, c2, c3, c4, c5 = st.columns(5)
for col, lbl, val, cls in [
    (c1, "Zones",   "50",  "blue"),
    (c2, "Towers",  "50",  "green"),
    (c3, "Alerts",  str(active), "red" if active > 0 else "green"),
    (c4, "AI Accuracy", f"{acc}%", "blue"),
    (c5, "Packets", str(st.session_state.total_packets), "green"),
]:
    with col:
        st.markdown(f"""
<div class="metric">
  <div class="metric-lbl">{lbl}</div>
  <div class="metric-val {cls}">{val}</div>
</div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────
# CONTROL PANEL
# ─────────────────────────────────────────
cc1, cc2, cc3, cc4 = st.columns([3, 2, 1, 1])
with cc1:
    zone_id = st.selectbox(
        "📍 Zone",
        options=list(ZONE_COORDS.keys()),
        format_func=lambda x: ZONE_COORDS[x][2]
    )
    st.session_state.selected_zone = zone_id
with cc2:
    speed = st.slider("⏱ Interval (s)", 1, 10,
                      st.session_state.refresh_speed)
    st.session_state.refresh_speed = speed
with cc3:
    st.write("")
    scan_btn = st.button("🔍 Scan Once",
                         use_container_width=True)
with cc4:
    st.write("")
    if st.session_state.auto_refresh:
        if st.button("⏹ Stop", use_container_width=True,
                     type="primary"):
            st.session_state.auto_refresh = False
            st.rerun()
    else:
        if st.button("▶ Auto-Scan",
                     use_container_width=True,
                     type="primary"):
            st.session_state.auto_refresh = True
            st.rerun()

# ─────────────────────────────────────────
# SCAN LOGIC
# ─────────────────────────────────────────
scan_result = None
if scan_btn:
    with st.spinner("Running AI fusion model..."):
        scan_result, _, scan_entry = run_scan(zone_id)
    level, lc = get_zone_level(
        scan_result["type"], scan_result["confidence"])
    if scan_result["alert"]:
        st.markdown(f"""
<div class="flash-card {'yellow' if level=='YELLOW' else ''}">
  <span style="background:{lc};color:#000;font-size:10px;
      font-weight:700;padding:2px 8px;border-radius:4px;">
    {level} ZONE
  </span>
  <span style="font-size:14px;font-weight:600;
      color:{lc};margin-left:10px;">
    🚨 {scan_result['type']} — {ZONE_COORDS[zone_id][2]}
    — {scan_result['confidence']}% confidence
  </span>
</div>""", unsafe_allow_html=True)
        show_relay_panel(zone_id, scan_result["type"],
                         scan_result["confidence"])
    else:
        st.success(f"✅ Normal — {ZONE_COORDS[zone_id][2]}"
                   f" — {scan_result['confidence']}%")

if st.session_state.auto_refresh:
    scan_result, _, scan_entry = run_scan(
        st.session_state.selected_zone)
    zname = ZONE_COORDS[st.session_state.selected_zone][2]
    level, lc = get_zone_level(
        scan_result["type"], scan_result["confidence"])
    if scan_result["alert"]:
        st.markdown(f"""
<div class="flash-card {'yellow' if level=='YELLOW' else ''}">
  <span style="background:{lc};color:#000;font-size:10px;
      font-weight:700;padding:2px 8px;border-radius:4px;">
    {level} ZONE
  </span>
  <span style="font-size:14px;font-weight:600;
      color:{lc};margin-left:10px;">
    🚨 {scan_result['type']} — {zname}
    — {scan_result['confidence']}%
  </span>
</div>""", unsafe_allow_html=True)
        show_relay_panel(st.session_state.selected_zone,
                         scan_result["type"],
                         scan_result["confidence"])
    else:
        st.success(f"✅ Auto-scan: Normal — {zname}")
    time.sleep(st.session_state.refresh_speed)
    st.rerun()

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────
# MAIN LAYOUT — 3 COLUMNS
# ─────────────────────────────────────────
left, mid, right = st.columns([2.2, 1.5, 1.3])

# ── LEFT — MAP + SEISMIC ──
with left:
    st.markdown("""<div class="sec-title">
      <span class="dot" style="background:#F85149"></span>
      Live risk map — India (50 zones)
    </div>""", unsafe_allow_html=True)

    m = folium.Map(location=[22.5, 82.0],
                   zoom_start=5,
                   tiles="CartoDB dark_matter")

    alerted_zones = {
        a["zone"]: a for a in st.session_state.alert_log
        if a["alert"]
    }

    for zid, (lat, lng, name) in ZONE_COORDS.items():
        if name in alerted_zones:
            entry  = alerted_zones[name]
            color  = entry["color"]
            radius = 12
        else:
            color  = "#3FB950"
            radius = 5
        folium.CircleMarker(
            location     = [lat, lng],
            radius       = radius,
            color        = color,
            fill         = True,
            fill_color   = color,
            fill_opacity = 0.8,
            popup        = folium.Popup(
                f"<b>{name}</b><br>"
                f"{'⚠ ' + alerted_zones[name]['type'] if name in alerted_zones else '✅ Normal'}",
                max_width=200),
            tooltip=name
        ).add_to(m)

    st_folium(m, width=None, height=400,
              returned_objects=[])

    st.markdown("<br>", unsafe_allow_html=True)

    # Seismic chart
    st.markdown("""<div class="sec-title">
      <span class="dot" style="background:#58A6FF"></span>
      Live seismic waveform
    </div>""", unsafe_allow_html=True)

    if st.session_state.seismic_history:
        hist = st.session_state.seismic_history
        fig  = go.Figure()
        fig.add_trace(go.Scatter(
            y=hist, mode="lines",
            line=dict(color="#58A6FF", width=1.5),
            fill="tozeroy",
            fillcolor="rgba(88,166,255,0.07)",
        ))
        spikes = [v if v > 0.5 else None for v in hist]
        fig.add_trace(go.Scatter(
            y=spikes, mode="lines",
            line=dict(color="#F85149", width=2),
            fill="tozeroy",
            fillcolor="rgba(248,81,73,0.12)",
        ))
        fig.add_hline(y=0.5, line_dash="dot",
            line_color="#F0883E", line_width=1,
            annotation_text="Warning",
            annotation_font_color="#F0883E",
            annotation_font_size=10)
        fig.add_hline(y=0.75, line_dash="dot",
            line_color="#F85149", line_width=1,
            annotation_text="Critical",
            annotation_font_color="#F85149",
            annotation_font_size=10)
        fig.update_layout(
            paper_bgcolor="#0A0E17",
            plot_bgcolor="#0A0E17",
            height=180,
            margin=dict(l=10, r=10, t=10, b=10),
            showlegend=False,
            xaxis=dict(showgrid=False,
                       showticklabels=False,
                       zeroline=False),
            yaxis=dict(showgrid=True,
                       gridcolor="#1E2535",
                       range=[0, 1.3],
                       tickfont=dict(
                           color="#5A6478", size=10))
        )
        st.plotly_chart(fig, use_container_width=True,
                        config={"displayModeBar": False})
    else:
        st.markdown(
            '<div style="height:180px;display:flex;'
            'align-items:center;justify-content:center;'
            'color:#5A6478;font-size:13px;">'
            'Run a scan to see seismic data</div>',
            unsafe_allow_html=True)

# ── MIDDLE — FLASH NEWS + ALERTS + BROADCAST ──
with mid:

    # Flash news feed
    st.markdown("""<div class="sec-title">
      <span class="dot" style="background:#F85149"></span>
      Flash news — zone status
    </div>""", unsafe_allow_html=True)

    if not st.session_state.flash_news:
        st.markdown(
            '<div style="color:#5A6478;font-size:13px;'
            'padding:10px 0;">No alerts yet.</div>',
            unsafe_allow_html=True)
    else:
        for flash in st.session_state.flash_news[:5]:
            lc   = flash["level_color"]
            lcls = ("" if flash["level"] == "RED"
                    else "yellow" if flash["level"] == "YELLOW"
                    else "green")
            st.markdown(f"""
<div class="flash-card {lcls}" style="padding:10px 12px;">
  <div style="display:flex;align-items:center;
      justify-content:space-between;margin-bottom:4px;">
    <span style="background:{lc};color:#000;font-size:9px;
        font-weight:700;padding:2px 7px;border-radius:3px;">
      {flash['level']} ZONE
    </span>
    <span style="font-size:10px;color:#5A6478;">
        {flash['time']}</span>
  </div>
  <div style="font-size:12px;font-weight:600;color:{lc};">
      {flash['headline']}</div>
  <div style="font-size:11px;color:#5A6478;margin-top:2px;">
      AI confidence: {flash['confidence']}%</div>
</div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Live alert feed
    st.markdown("""<div class="sec-title">
      <span class="dot" style="background:#F85149"></span>
      Live alert feed
    </div>""", unsafe_allow_html=True)

    if not st.session_state.alert_log:
        st.markdown(
            '<div style="color:#5A6478;font-size:13px;">'
            'Run a sensor scan to see alerts.</div>',
            unsafe_allow_html=True)
    else:
        for entry in st.session_state.alert_log[:8]:
            css   = entry["css"]
            color = entry["color"]
            icon  = ("!" if css in ("crit","warn","info","purp")
                     else "✓")
            st.markdown(f"""
<div class="alert-row {css}">
  <div class="alert-ico {css}">{icon}</div>
  <div style="flex:1;">
    <div class="alert-title">{entry['type']}</div>
    <div class="alert-sub">
      {entry['zone']}<br>
      {entry['confidence']}% · {entry['severity']}
      · Rain {entry['rain']}mm
      · Wind {entry['wind']}km/h
    </div>
  </div>
  <div class="alert-time">{entry['time']}</div>
</div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Broadcast console
    st.markdown("""<div class="sec-title">
      <span class="dot" style="background:#F0883E"></span>
      Broadcast console — USSD / SMS
    </div>""", unsafe_allow_html=True)

    bc_msg    = st.text_input("", max_chars=15,
                               placeholder="EVACUATE NORTH",
                               label_visibility="collapsed")
    bits_used = len(bc_msg.encode()) * 8
    pct       = min(int(bits_used / 120 * 100), 100)
    bc        = ("#F85149" if bits_used > 100
                 else "#F0883E" if bits_used > 70
                 else "#3FB950")
    st.markdown(f"""
<div style="background:#07090F;border:1px solid #1E2535;
    border-radius:6px;padding:10px 12px;margin-bottom:8px;">
  <div style="display:flex;justify-content:space-between;
      font-size:11px;color:#5A6478;margin-bottom:5px;">
    <span>Bits used</span>
    <span style="color:{bc}">{bits_used} / 120</span>
  </div>
  <div style="height:3px;background:#1E2535;
      border-radius:2px;overflow:hidden;">
    <div style="width:{pct}%;height:100%;
        background:{bc};border-radius:2px;"></div>
  </div>
</div>""", unsafe_allow_html=True)
    if st.button("📡 Broadcast to all towers",
                 use_container_width=True):
        if bc_msg:
            st.success(f"✅ '{bc_msg}' sent ({bits_used} bits)")
        else:
            st.warning("Type a message first.")

# ── RIGHT — AI SCORES + COMPRESSION + TOWERS ──
with right:

    # AI confidence
    st.markdown("""<div class="sec-title">
      <span class="dot" style="background:#58A6FF"></span>
      AI confidence scores
    </div>""", unsafe_allow_html=True)

    if st.session_state.alert_log:
        latest = st.session_state.alert_log[0]
        for name, prob in latest["probs"].items():
            color, _ = DISASTER_COLORS.get(
                name, ("#8B949E", "norm"))
            st.markdown(f"""
<div>
  <div class="conf-row">
    <span style="font-size:12px;color:#C9D1D9;">{name}</span>
    <span style="font-size:12px;font-weight:600;
        color:{color};">{prob}%</span>
  </div>
  <div class="conf-bar">
    <div class="conf-fill"
         style="width:{prob}%;background:{color};"></div>
  </div>
</div>""", unsafe_allow_html=True)

        # Zone level indicator
        level, lc = get_zone_level(
            latest["type"], latest["confidence"])
        st.markdown(f"""
<div style="background:#0F1420;border:1px solid {lc};
    border-radius:8px;padding:10px;text-align:center;
    margin-bottom:12px;">
  <div style="font-size:10px;color:#5A6478;margin-bottom:4px;">
      Zone classification</div>
  <div style="font-size:20px;font-weight:700;color:{lc};">
      {level}</div>
  <div style="font-size:10px;color:#5A6478;margin-top:2px;">
      {latest['type']}</div>
</div>""", unsafe_allow_html=True)

    else:
        st.markdown(
            '<div style="color:#5A6478;font-size:13px;">'
            'Run a scan to see scores.</div>',
            unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Compression console
    st.markdown("""<div class="sec-title">
      <span class="dot" style="background:#A5A3FF"></span>
      Compression — patent core
    </div>""", unsafe_allow_html=True)

    if st.session_state.alert_log:
        latest = st.session_state.alert_log[0]
        st.markdown(f"""
<div class="pkt">
  <div class="pkt-row">
    <span class="pkt-k">Packet</span>
    <span class="pkt-v">{latest['packet']}</span>
  </div>
  <div class="pkt-row">
    <span class="pkt-k">Size</span>
    <span class="pkt-v">48 bits (92% saved)</span>
  </div>
  <div class="pkt-row">
    <span class="pkt-k">Status</span>
    <span class="pkt-v g">Lossless ✓</span>
  </div>
  <div style="margin-top:8px;font-size:10px;
      color:#534AB7;line-height:1.6;">
    {latest['bits']}
  </div>
</div>""", unsafe_allow_html=True)

        # Last reading
        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown("""<div class="sec-title">
          <span class="dot" style="background:#F0883E"></span>
          Last reading
        </div>""", unsafe_allow_html=True)
        e = latest
        st.markdown(f"""
<div class="info-box">
  <b>Zone</b><br>{e['zone']}<br>
  <b>Type</b><br>{e['type']}<br>
  <b>Confidence</b><br>{e['confidence']}%<br>
  <b>Rain</b><br>{e['rain']} mm/hr<br>
  <b>Wind</b><br>{e['wind']} km/h<br>
  <b>Pressure</b><br>{e['pressure']} hPa<br>
  <b>Slope</b><br>{e['slope']}
</div>""", unsafe_allow_html=True)
    else:
        st.markdown(
            '<div style="color:#5A6478;font-size:13px;">'
            'Run a scan to see data.</div>',
            unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Tower health
    st.markdown("""<div class="sec-title">
      <span class="dot"></span>
      Tower health
    </div>""", unsafe_allow_html=True)

    for code, loc, color, status in [
        ("CH-02", "Chamoli",     "#F85149", "Anomaly"),
        ("PT-08", "Pithoragarh", "#F0883E", "High load"),
        ("UK-11", "Uttarkashi",  "#3FB950", "Normal"),
        ("RK-07", "Rishikesh",   "#3FB950", "Normal"),
        ("BH-04", "Bhatwari",    "#3FB950", "Normal"),
        ("GK-01", "Gangtok",     "#3FB950", "Normal"),
        ("WD-03", "Wayanad",     "#3FB950", "Normal"),
    ]:
        st.markdown(f"""
<div class="tower-row">
  <div class="tdot" style="background:{color}"></div>
  <div class="tname"><b>{code}</b> — {loc}</div>
  <div class="tstatus" style="color:{color}">{status}</div>
</div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown(f"""
<div class="info-box">
  <b>System</b><br>DisasterWatch India v2.0<br>
  <b>Disaster types</b><br>
  Landslide · Flood · Earthquake · Cyclone<br>
  <b>Model</b><br>4-stream LSTM Fusion<br>
  <b>Patent</b><br>48-bit lossless compression<br>
  <b>Coverage</b><br>50 zones · 15 states<br>
  <b>Updated</b><br>{now.strftime("%d %b %Y %H:%M")}
</div>""", unsafe_allow_html=True)