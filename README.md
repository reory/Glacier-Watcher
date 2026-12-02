# Glacier Watcher 🏔️⚡⏱️

![Last Commit](https://img.shields.io/github/last-commit/reory/Glacier-Watcher?cacheSeconds=60)
![Repo Size](https://img.shields.io/github/repo-size/reory/Glacier-Watcher?cacheSeconds=60)
![License](https://img.shields.io/badge/License-MIT-green)

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Reflex](https://img.shields.io/badge/Reflex-7e61ff?style=for-the-badge&logo=rocket&logoColor=white)

Real-Time Glacier Hazard Monitoring & Early Warning System

Glacier Watcher combines a Python monitoring engine with a Reflex dashboard to process telemetry data and visualise hazard alerts.

---

## 🗒️ Table of Contents

- [Why Was This Built?](#-why-was-this-built)
- [Screenshots](#-screenshots)
- [Project Structure](#-project-structure)
- [Features](#-features)
- [Quick Start](#-quickstart-guide)
- [Architecture](#️-architecture)
- [Inspiration & Global Impact](#-inspiration--global-impact)
- [Testing](#-testing)
- [Roadmap Features](#️-roadmap-features)

---

## 💡 Why Was This Built?

Glacial lake outburst floods and ice-detachment landslides occur with minimal notice in remote alpine regions. Standard monitoring systems are often fragmented or lack unified real-time visual telemetries for emergency response teams.

**Glacier Watcher demonstrates:**

- **Low-Latency Risk Evaluation:** Continuous evaluation of incoming multi-sensor data against dynamic hazard conditions.

- **Non-Blocking Reactive Streaming:** WebSockets and async background workers deliver real-time data to client browsers without UI blocking.

- **Decoupled Escalation Engine:** Stateful alert debouncing ensures emergency dispatch channels (webhooks, UI toasts) fire on escalation while preventing toast/webhook notification spam.

---

## 📸 Screenshots

<details>
    <summary>click here</summary>

Dashboard of Glacier Watcher Alert System
![UI of GlacierWatcher Dashboard](screenshots/glacier_watcher.png)

- **Active Stream Controls:** The top control button shows "Stop Stream", indicating the live data telemetry loop is currently running.

- **Dynamic Hazard Threshold Calibration:** 
This is a Monitoring station dropdown list view, so a user can view all the stations being monitored.

- **Preset Control Buttons:** Nominal Baseline, Thermal Thaw, Seismic Collapse
These buttons can be clicked in conjunction with Start Live Stream to test specific edge-case alerts.

- **Elevated Surface Temperature:** 12.0 °C indicates warm high-altitude conditions facilitating accelerated ice melt.

- **Subsiding Seismic Activity:** Current force sits at M0.9 EQ, having returned to ambient levels after a sudden M5.2 spike at timestamp 13:02:03.

- **Critical Water Level Surge:** Downstream water depth has surged to 7.80 m (+5.80 m above baseline), signifying a massive flash debris flood.

- **Active Evacuation Status:** Red alert banner displays EVACUATE: Immediate River Surge In Progress with the command to "BROADCAST EMERGENCY EVACUATION ALERTS DOWNSTREAM IMMEDIATELY."

- Time-Series Charts (Disaster Cascade):

- **Kinetic Seismic Magnitude (Right):** Shows the initial impact peak of the ice/rock detachment at 13:02:03.

- **Downstream River Surge (Left):** Shows the sharp exponential flood level jump at 13:02:03 following the initial seismic impact.

</details>

---

## 📁 Project Structure

<details>
    <summary>click here</summary>

```plaintext
glacier_watcher/
│
├── config/
│   └── settings.py          # Thresholds, baseline metrics, and tick rates
├── core/
│   ├── engine.py            # WarningEngine evaluation logic
│   ├── notifier.py          # Non-blocking HTTP webhook dispatcher
│   └── simulator.py         # Async telemetry stream generator
├── models/
│   └── telemetry.py         # Dataclasses & AlertLevel schemas
|   glacier_watcher/
|   ├── __init__.py
|   ├── glacier_watcher.py   # Main app entry point (rx.App & routes)
|   ├── state.py             # DashboardState & reactive logic
|   └── components/          # UI-only components subfolder
|       ├── __init__.py
|       ├── banner.py
|       ├── charts.py
|       ├── controls.py
|       ├── header.py
|       └── metrics.py
├── tests/                   # Pytest testing suite
|   ├──test_engine.py
|   ├──test_notifier.py 
|   ├── test_simulator.py 
|   └── test_state.py  
├── rxconfig.py             # Reflex workspace & plugin configuration
├── pyproject.toml          # Project dependencies
├── CONTRIBUTING.md
├── LICENSE.md
└── README.md
```

</details>

---

## 🚀 Features

### 📊 Real-Time Metrics & Interactive Charts: 
Live time-series area and line charts tracking river water levels and kinetic seismic magnitude (M0.0–M8.0).

### 🚨 Dynamic Hazard Escalation: 
Automated status banners transition across GREEN (Normal), YELLOW (Advisory), ORANGE (Warning), and RED (EVACUATE).

### 🔔 Live Toast & Outbound Webhook Alerts:
Immediate top-right UI toast notifications and non-blocking asynchronous Webhook dispatches when critical levels (ORANGE/RED) are breached.

### ⚡ Built for Speed: 
Zero-dependency uv environment workflow with strict Ruff linting compliance.

---

## 🚦 Quickstart Guide

Prerequisites
Ensure you have Python 3.10+ and uv installed on your system.

```bash
# Install uv if you haven't already
pip install uv
```
### Installation & Run

Clone the repository:

```Bash
git clone https://github.com/reory/glacier_watcher.git
cd glacier_watcher
```

### Set up the virtual environment and install dependencies:

```bash
uv sync
# Activate virtual environment:

# macOS/Linux: 
source .venv/bin/activate

# Windows: 
.venv\Scripts\activate
```

### Initialise Reflex:

```Bash
uv run reflex init
```

### Launch the Dashboard:

```Bash
uv run reflex run
```

Open http://localhost:3000 in your browser and click "Start Live Stream" to watch the simulation pipeline in real time!

---

## 🏗️ Architecture

Glacier Watcher consists of two layers:

- **Reflex Dashboard** - Interactive web UI for visualising telemetry, alerts, and system state.
- **Python Monitoring Engine** - Backend pipeline that generates telemetry, evaluates hazard conditions, and produces alert events.

The monitoring engine can run independently from the dashboard via:

```bash
uv run python main.py
```

---

## 🌏 Inspiration & Global Impact

Inspired by glacier-related disasters in Nepal, Glacier Watcher explores how real-time telemetry and early-warning systems can help monitor hazards in remote mountain regions.

---

## 🧪 Testing

Run the test suite:

```bash
uv run pytest
```

---

## 🛣️ Roadmap Features

- [x] **Light / Dark Theme Switcher:** Add a theme toggle using Reflex's built-in `rx.color_mode.button()`.
- [x] **CSV Data Export:** Add an "Export Telemetry" button to download `self.history` buffer data as a `.csv`.
- [x] **Configurable Warning Thresholds:** Expose UI input fields so users can modify dynamic risk parameters without changing code.
- [x] **Audio Alert Chime:** Trigger an `HTML5` audio alarm when the alert status escalates to RED.
- [x] **Simulation Scenario Controls:** Add preset buttons (*Thermal Thaw*, *Lake Burst*, *Avalanche*) to test specific edge-case alerts.
- [x] **Multi-Location Station Selector:** Add a dropdown menu to switch telemetry views between different alpine stations.
- [ ] **Interactive Regional GIS Map:** Integrate an interactive Mapbox/Leaflet component (`rx.mapbox` or `Leaflet`) displaying high-altitude sensor node locations, topographic contour hazard lines, and downstream river zones.
- [ ] **Database Persistence:** Connect backend telemetry to SQLite or PostgreSQL via SQLModel for long-term data retention and data analysis.

---

* **Built by Roy Peters** 😊
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Roy%20Peters-0077B5?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/roy-p-74980b382/)
