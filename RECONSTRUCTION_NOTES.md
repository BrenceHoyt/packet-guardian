# Reconstruction Notes

Original uploaded folder name: `AnomalyDetector`

The original project contained these major parts:

- Flask control dashboard: `packetdatacontrol.py`
- Socket server: `PacketDataServer.py`
- Data cleaning script: `NetworkDataTrafficCleaner.py`
- Isolation Forest training script: `NetworkDataTrafficIsolationForest.py`
- Anomaly simulator: `anomalysimulator.py`
- Anomaly cross-reference script: `anomalycrossreferencer.py`
- Templates: `index.html`, `controls.html`, `feed.html`
- Generated artifacts: CSV files, model pickle files, encoder pickle files
- Windows binary: `Packet Sniffer.exe`

For the reconstructed GitHub repository, source files were reorganized and renamed using lowercase Python-friendly file names. Generated data, trained model files, and executables should generally stay out of the public repo and be regenerated locally.

Important fixes made during reconstruction:

- Added a project README, requirements file, license, and `.gitignore`.
- Moved source scripts under `src/packet_guardian/`.
- Moved helper scripts under `tools/`.
- Updated scripts to use paths relative to the repository root.
- Updated the socket server to accept `collection` or `realtime` from the command line.
- Updated the Flask app to launch the socket server with the selected mode.
- Fixed the dashboard link so the real-time feed page points to `/feed` rather than the JSON endpoint.
