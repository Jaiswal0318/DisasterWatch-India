# 🛡️ DisasterWatch India

### AI-Powered Hyper-Local Disaster Warning & Forecasting System

> An intelligent disaster-risk monitoring and early-warning platform designed for communities where reliable internet connectivity and communication infrastructure cannot always be guaranteed.

![Status](https://img.shields.io/badge/Status-Under%20Development-yellow)
![Python](https://img.shields.io/badge/Python-3.x-blue)
![Flutter](https://img.shields.io/badge/Flutter-Mobile%20App-blue)
![AI/ML](https://img.shields.io/badge/AI%2FML-TensorFlow-orange)
![License](https://img.shields.io/badge/License-TBD-lightgrey)

---

## 🌍 Overview

**DisasterWatch India** is an AI-powered hyper-local disaster warning and forecasting system being developed to help identify potential natural-disaster risks and communicate alerts in environments where conventional internet-based warning systems may be unreliable.

The system combines multiple environmental and communication signals, including:

- 🌎 Seismic activity
- 📡 GSM/network anomalies
- 🌧️ Rainfall
- ⛰️ Terrain slope
- 💨 Wind speed
- 🌡️ Atmospheric pressure

These signals are processed using a multi-source AI model to estimate disaster risk and support early-warning decisions.

The project currently focuses on:

- 🌊 Flood Risk
- ⛰️ Landslide Risk
- 🌎 Earthquake Detection
- 🌀 Cyclone Risk
- ✅ Normal Conditions

> **Project Status:** DisasterWatch India is currently under active development. The models, forecasting mechanisms, interfaces, and alerting architecture are experimental and are being continuously improved.

---

## 🎯 Problem

Disaster-prone regions can face serious communication challenges during emergencies.

Traditional warning systems may depend on:

- Reliable internet connectivity
- Centralized infrastructure
- Smartphones or data-enabled devices
- Continuous access to communication networks
- Information from isolated monitoring systems

During floods, earthquakes, landslides, cyclones, or other major events, some of this infrastructure may become degraded or unavailable.

DisasterWatch India explores how **AI-based multi-source risk analysis combined with lightweight alert delivery** could provide another layer of resilience.

---

## 💡 Proposed Solution

DisasterWatch India is being designed around four major components:

### 1. 🧠 Multi-Source AI Risk Detection

Environmental and communication signals are processed together rather than relying on a single sensor.

The AI pipeline analyzes signals such as:

```text
Seismic Data
     │
GSM / Network Data
     │
Rainfall + Terrain
     │
Wind + Atmospheric Pressure
     │
     ▼
Multi-Source AI Fusion
     │
     ▼
Disaster Risk Classification
```

The objective is to allow the system to consider multiple indicators when estimating risk.

---

### 2. 🔮 Short-Term Risk Forecasting

The platform includes an experimental forecasting component designed to estimate disaster risk over upcoming time windows.

Current development includes forecasts for:

- 6 hours
- 12 hours
- 24 hours

Forecasts are generated from recent environmental trends and risk indicators.

---

### 3. 🖥️ War Room Dashboard

A real-time monitoring dashboard provides a centralized interface for visualizing system activity.

The dashboard is designed to show:

- Current system status
- Sensor readings
- AI-generated risk predictions
- Confidence levels
- Active alerts
- Historical alerts
- Forecasted risk
- Geographic monitoring information

This interface is intended for monitoring and emergency-coordination scenarios.

---

### 4. 📡 Lightweight Alert Delivery

DisasterWatch India is also exploring compact alert representation and low-bandwidth communication strategies.

The objective is to reduce the amount of information required to transmit an emergency alert while preserving essential information such as:

- Disaster category
- Severity
- Affected zone
- Recommended action
- Confidence
- Time information
- Integrity verification

This component is experimental and remains under active research and development.

---

## 🧠 AI Architecture

The current AI system uses multiple processing streams for different types of input data.

```text
                  ┌──────────────────┐
                  │  Seismic Signals │
                  └────────┬─────────┘
                           │
                           ▼
                     LSTM Processing

                  ┌──────────────────┐
                  │   GSM Signals    │
                  └────────┬─────────┘
                           │
                           ▼
                     Dense Network

                  ┌──────────────────┐
                  │ Rainfall / Slope │
                  └────────┬─────────┘
                           │
                           ▼
                     Neural Network

                  ┌──────────────────┐
                  │ Wind / Pressure  │
                  └────────┬─────────┘
                           │
                           ▼
                     Neural Network

                           │
                           ▼
                 Multi-Source Fusion
                           │
                           ▼
                   Attention Mechanism
                           │
                           ▼
                  Risk Classification
```

The current classification pipeline supports five states:

```text
Normal
Landslide Risk
Flood Risk
Earthquake
Cyclone
```

---

## ✨ Current Features

| Feature | Status |
|---|---|
| Multi-source sensor simulation | ✅ Implemented |
| AI-based disaster classification | ✅ Implemented |
| Seismic sequence processing | ✅ Implemented |
| GSM anomaly analysis | ✅ Implemented |
| Rainfall & terrain analysis | ✅ Implemented |
| Wind & pressure analysis | ✅ Implemented |
| Multi-source neural fusion | ✅ Implemented |
| Attention-based fusion | ✅ Implemented |
| War Room dashboard | 🚧 In Development |
| Historical sensor storage | 🚧 In Development |
| Risk forecasting | 🚧 In Development |
| Flutter application | 🚧 In Development |
| Low-bandwidth alert mechanism | 🧪 Experimental |
| Real-world sensor integration | 📋 Planned |
| Production deployment | 📋 Planned |

---

## 🛠️ Technology Stack

### AI / Machine Learning

- Python
- TensorFlow / Keras
- NumPy
- Pandas
- Scikit-learn

### Dashboard & Visualization

- Streamlit
- Plotly
- Folium

### Mobile Application

- Flutter
- Dart

### Data Storage

- SQLite

### Development

- Git
- GitHub
- VS Code

---

## 📁 Project Structure

```text
DisasterWatch-India/
│
├── compression.py
├── dashboard.py
├── database.py
├── model.py
├── model_info.json
├── predictor.py
├── simulator.py
├── requirements.txt
├── README.md
│
└── disaster_watch/
    ├── lib/
    ├── android/
    ├── ios/
    ├── web/
    ├── windows/
    ├── linux/
    ├── macos/
    └── pubspec.yaml
```

Generated datasets, trained model artifacts, local databases, development environments, and private research documentation are intentionally excluded from version control.

---

## ⚙️ Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Jaiswal0318/DisasterWatch-India.git
cd DisasterWatch-India
```

### 2. Create a Python virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🧪 Generate Simulation Data

The project includes a sensor simulator for development and testing.

```bash
python simulator.py
```

This generates simulated environmental data for model experimentation.

> Simulated data is used for development. It should not be interpreted as validated real-world disaster data.

---

## 🧠 Train the AI Model

After generating the development dataset:

```bash
python model.py
```

The training pipeline builds the multi-source fusion model and generates the local model artifact used by the prediction components.

---

## 🖥️ Run the War Room Dashboard

```bash
streamlit run dashboard.py
```

The dashboard provides access to monitoring, predictions, alerts, and forecasting functionality currently implemented in the project.

---

## 📱 Flutter Application

Move into the Flutter application:

```bash
cd disaster_watch
```

Install dependencies:

```bash
flutter pub get
```

Run the application:

```bash
flutter run
```

---

## 🔄 System Workflow

```text
Environmental / Network Signals
              │
              ▼
      Data Collection Layer
              │
              ▼
       Preprocessing Layer
              │
              ▼
      Multi-Source AI Model
              │
              ▼
       Risk Classification
              │
       ┌──────┴──────┐
       ▼             ▼
   Forecasting     Alert Engine
       │             │
       ▼             ▼
 War Room UI    Alert Delivery
       │
       ▼
 Mobile Interface
```

---

## 🗺️ Development Roadmap

### Phase 1 — Prototype

- [x] Sensor simulation
- [x] Multi-source AI architecture
- [x] Initial disaster classification
- [x] Local database
- [x] Initial dashboard
- [x] Flutter application foundation

### Phase 2 — Current Development

- [ ] Improve model evaluation
- [ ] Improve forecasting accuracy
- [ ] Refine War Room interface
- [ ] Improve Flutter application
- [ ] Connect dashboard and mobile workflows
- [ ] Improve alert generation
- [ ] Add better geographic visualization
- [ ] Expand testing

### Phase 3 — Future Research

- [ ] Integrate real sensor/API data
- [ ] Validate models against real-world datasets
- [ ] Evaluate low-bandwidth communication mechanisms
- [ ] Implement secure alert authentication
- [ ] Add offline-first functionality
- [ ] Conduct performance and reliability testing
- [ ] Explore scalable cloud/edge deployment

---

## ⚠️ Important Disclaimer

DisasterWatch India is currently a **research and development prototype**.

It is **not a certified emergency-warning system** and should not be used as the sole basis for evacuation, emergency response, or other safety-critical decisions.

Current predictions may rely on simulated or experimental data and have not been validated for operational disaster management.

---

## 🔐 Research & Intellectual Property

Some components of DisasterWatch India involve ongoing research into low-bandwidth emergency communication, data representation, AI-based sensor fusion, and resilient alert delivery.

Detailed implementation and research material for certain experimental components may therefore not be included in the public repository.

---

## 🤝 Contributions

The project is currently under active development.

Suggestions, technical feedback, bug reports, and research discussions are welcome through GitHub Issues.

---

## 👨‍💻 Developer

**Abhishek Jaiswal**

B.Tech CSE — Artificial Intelligence & Machine Learning  
St. Andrews Institute of Technology and Management

Interested in:

- Artificial Intelligence & Machine Learning
- Software Engineering
- AI Agents
- Full-Stack Development
- Cloud Technologies
- Real-World AI Systems

---

## ⭐ Support

If you find DisasterWatch India interesting, consider giving the repository a ⭐.

It helps support the continued development of the project.

---

### 🛡️ DisasterWatch India

**Detect Earlier • Understand Risk • Communicate Faster**
