from pathlib import Path
import argparse
import csv
import socket

import joblib
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[2]
COLLECTION_FILE = BASE_DIR / "data" / "raw" / "network_traffic.csv"
ANOMALY_FILE = BASE_DIR / "data" / "processed" / "anomalies.csv"
MODEL_FILE = BASE_DIR / "models" / "anomaly_model.pkl"
SRC_IP_ENCODER_FILE = BASE_DIR / "models" / "src_ip_encoder.pkl"
DST_IP_ENCODER_FILE = BASE_DIR / "models" / "dst_ip_encoder.pkl"

BATCH_SIZE = 10
HOST = "127.0.0.1"
PORT = 8080


def save_to_csv(data, file_name: Path) -> None:
    file_name.parent.mkdir(parents=True, exist_ok=True)
    with file_name.open(mode="a", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(data)


def load_realtime_assets():
    model = joblib.load(MODEL_FILE)
    src_ip_encoder = joblib.load(SRC_IP_ENCODER_FILE)
    dst_ip_encoder = joblib.load(DST_IP_ENCODER_FILE)
    return model, src_ip_encoder, dst_ip_encoder


def process_batch(batch, mode, model=None, src_ip_encoder=None, dst_ip_encoder=None) -> None:
    if mode == "collection":
        for features in batch:
            save_to_csv(features, COLLECTION_FILE)
        return

    columns = ["packet_size", "protocol", "src_ip", "dst_ip", "time_interval"]
    try:
        features_df = pd.DataFrame(batch, columns=columns)

        features_df["src_ip"] = features_df["src_ip"].apply(
            lambda x: src_ip_encoder.transform([x])[0]
            if x in src_ip_encoder.classes_
            else src_ip_encoder.transform(["unknown"])[0]
        )
        features_df["dst_ip"] = features_df["dst_ip"].apply(
            lambda x: dst_ip_encoder.transform([x])[0]
            if x in dst_ip_encoder.classes_
            else dst_ip_encoder.transform(["unknown"])[0]
        )

        features_df["packet_size"] = pd.to_numeric(features_df["packet_size"], errors="coerce")
        features_df["protocol"] = pd.to_numeric(features_df["protocol"], errors="coerce")
        features_df["time_interval"] = pd.to_numeric(features_df["time_interval"], errors="coerce")
        features_df = features_df.dropna()

        predictions = model.predict(features_df)
        for i, prediction in enumerate(predictions):
            if prediction == -1:
                print(f"Anomaly detected: {batch[i]}", flush=True)
                save_to_csv(batch[i], ANOMALY_FILE)
            else:
                print(f"Normal traffic: {batch[i]}", flush=True)
    except Exception as exc:
        print(f"Error during batch processing: {exc}", flush=True)


def start_server(mode: str) -> None:
    print(f"Server running in {mode} mode on {HOST}:{PORT}...", flush=True)

    model = src_ip_encoder = dst_ip_encoder = None
    if mode == "realtime":
        model, src_ip_encoder, dst_ip_encoder = load_realtime_assets()

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen(5)

    batch = []
    while True:
        client, address = server.accept()
        try:
            raw_data = client.recv(4096)
            try:
                data = raw_data.decode("utf-8")
            except UnicodeDecodeError:
                print("Warning: Received non-UTF-8 data. Processing as raw bytes.", flush=True)
                data = raw_data.hex()

            if data:
                print(f"Received batch: {data}", flush=True)
                packets = data.strip().split("\n")
                for packet in packets:
                    features = packet.split(",")
                    if len(features) == 5:
                        batch.append(features)
                    else:
                        print(f"Invalid packet structure: {packet}", flush=True)

                    if len(batch) >= BATCH_SIZE:
                        process_batch(batch, mode, model, src_ip_encoder, dst_ip_encoder)
                        batch = []
        except Exception as exc:
            print(f"Error while processing data from client {address}: {exc}", flush=True)
        finally:
            client.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Packet Guardian socket data server")
    parser.add_argument("mode", choices=["collection", "realtime"], nargs="?", default="realtime")
    args = parser.parse_args()
    start_server(args.mode)


if __name__ == "__main__":
    main()
