# Packet Guardian

Packet Guardian is a Python-based network traffic anomaly detection project. It collects packet feature data, cleans and prepares a dataset, trains an Isolation Forest model, and provides a small Flask control dashboard for running the packet data server and viewing anomaly detection output.

## Project status

This repository is a reconstruction of the original Packet Guardian / AnomalyDetector project. The core scripts have been preserved and reorganized into a cleaner GitHub-friendly structure.

## Features

- Collect network packet feature data over a local socket server
- Clean raw packet traffic data into a model-ready CSV
- Train an Isolation Forest anomaly detection model
- Save trained model and IP encoders with `joblib`
- Run real-time anomaly detection on incoming packet features
- Log detected anomalies to CSV
- Simulate abnormal network activity with Scapy
- Basic Flask dashboard for controls and live feed

## Repository structure

```text
packet-guardian/
├── app.py                              # Flask dashboard/control panel
├── requirements.txt                    # Python dependencies
├── src/
│   └── packet_guardian/
│       ├── data_cleaner.py             # Cleans raw packet data
│       ├── train_isolation_forest.py   # Trains anomaly detection model
│       └── packet_data_server.py       # Socket server for collection/realtime detection
├── templates/
│   ├── index.html
│   ├── controls.html
│   └── feed.html
├── tools/
│   ├── anomaly_simulator.py            # Sends simulated anomalous packets
│   └── anomaly_cross_referencer.py     # Reviews anomaly log categories
├── data/
│   ├── raw/                            # Raw traffic CSVs, ignored by git
│   └── processed/                      # Cleaned/anomaly CSVs, ignored by git
└── models/                             # Trained model/encoders, ignored by git
```

## Setup

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```bash
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Workflow

### 1. Collect or provide raw packet data

Raw packet data should use this column order:

```text
packet_size,protocol,src_ip,dst_ip,time_interval
```

Place raw data at:

```text
data/raw/network_traffic.csv
```

### 2. Clean the dataset

```bash
python src/packet_guardian/data_cleaner.py
```

This creates:

```text
data/processed/cleaned_network_traffic.csv
```

### 3. Train the anomaly detection model

```bash
python src/packet_guardian/train_isolation_forest.py
```

This creates:

```text
models/anomaly_model.pkl
models/src_ip_encoder.pkl
models/dst_ip_encoder.pkl
```

### 4. Run the packet data server

Collection mode:

```bash
python src/packet_guardian/packet_data_server.py collection
```

Real-time anomaly detection mode:

```bash
python src/packet_guardian/packet_data_server.py realtime
```

### 5. Run the Flask dashboard

```bash
python app.py
```

Then open the local Flask URL shown in your terminal.

## GitHub notes

Generated CSV files, trained model files, virtual environments, caches, and executable files are ignored by `.gitignore`. This keeps the public repository cleaner and safer. If a model file or dataset is required, document how to regenerate it rather than committing large or binary artifacts.

## Security note

This project is intended for local experimentation and learning. Do not run packet capture tools, anomaly simulators, or socket servers on networks you do not own or have permission to test.
