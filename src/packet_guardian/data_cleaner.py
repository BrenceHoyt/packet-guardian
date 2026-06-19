from pathlib import Path
import random

import pandas as pd
from sklearn.preprocessing import MinMaxScaler

BASE_DIR = Path(__file__).resolve().parents[2]
INPUT_FILE = BASE_DIR / "data" / "raw" / "network_traffic.csv"
OUTPUT_FILE = BASE_DIR / "data" / "processed" / "cleaned_network_traffic.csv"

HEADERS = ["packet_size", "protocol", "src_ip", "dst_ip", "time_interval"]


def main() -> None:
    data = pd.read_csv(INPUT_FILE, header=None, names=HEADERS)
    print(f"Initial number of rows: {len(data)}")

    data = data.drop_duplicates()
    print(f"Rows after removing duplicates: {len(data)}")

    data["packet_size"] = pd.to_numeric(data["packet_size"], errors="coerce")
    data["protocol"] = pd.to_numeric(data["protocol"], errors="coerce")
    data["time_interval"] = pd.to_numeric(data["time_interval"], errors="coerce")

    data = data.dropna()
    print(f"Rows after handling NaN values: {len(data)}")

    if (data["time_interval"] == 0).any():
        median_time_interval = data.loc[data["time_interval"] > 0, "time_interval"].median()
        data["time_interval"] = data["time_interval"].replace(0, median_time_interval)

    valid_data = (
        (data["packet_size"] > 0)
        & (data["protocol"] >= 0)
        & (data["protocol"] <= 255)
        & (data["time_interval"] > 0)
    )
    data = data[valid_data]
    print(f"Rows after validating ranges: {len(data)}")

    scaler = MinMaxScaler()
    data[["packet_size", "time_interval"]] = scaler.fit_transform(
        data[["packet_size", "time_interval"]]
    )

    num_anomalies = int(len(data) * 0.05)
    anomalies = []
    for _ in range(num_anomalies):
        anomalies.append(
            {
                "packet_size": random.choice([99999, 0]),
                "protocol": random.choice([999, -1]),
                "src_ip": random.choice(["192.168.999.999", "256.256.256.256"]),
                "dst_ip": random.choice(["10.0.0.1", "8.8.8.8"]),
                "time_interval": random.uniform(0.001, 100.0),
            }
        )

    anomalies_df = pd.DataFrame(anomalies)
    data["label"] = 0
    anomalies_df["label"] = 1

    combined_data = pd.concat([data, anomalies_df])
    combined_data = combined_data.sample(frac=1, random_state=42).reset_index(drop=True)

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    combined_data.to_csv(OUTPUT_FILE, index=False)
    print(f"Cleaned dataset saved to {OUTPUT_FILE}")
    print(f"Final dataset contains {len(combined_data)} rows with {num_anomalies} anomalies.")


if __name__ == "__main__":
    main()
