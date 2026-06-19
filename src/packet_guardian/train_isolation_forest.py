from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_FILE = BASE_DIR / "data" / "processed" / "cleaned_network_traffic.csv"
MODEL_DIR = BASE_DIR / "models"
MODEL_FILE = MODEL_DIR / "anomaly_model.pkl"
SRC_IP_ENCODER_FILE = MODEL_DIR / "src_ip_encoder.pkl"
DST_IP_ENCODER_FILE = MODEL_DIR / "dst_ip_encoder.pkl"


def main() -> None:
    data = pd.read_csv(DATA_FILE)

    X = data.drop("label", axis=1)
    y = data["label"]

    src_ip_encoder = LabelEncoder()
    dst_ip_encoder = LabelEncoder()

    src_ip_encoder.fit(X["src_ip"])
    dst_ip_encoder.fit(X["dst_ip"])

    src_ip_encoder.classes_ = np.append(src_ip_encoder.classes_, "unknown")
    dst_ip_encoder.classes_ = np.append(dst_ip_encoder.classes_, "unknown")

    X["src_ip"] = X["src_ip"].apply(lambda x: x if x in src_ip_encoder.classes_ else "unknown")
    X["src_ip"] = src_ip_encoder.transform(X["src_ip"])

    X["dst_ip"] = X["dst_ip"].apply(lambda x: x if x in dst_ip_encoder.classes_ else "unknown")
    X["dst_ip"] = dst_ip_encoder.transform(X["dst_ip"])

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(src_ip_encoder, SRC_IP_ENCODER_FILE)
    joblib.dump(dst_ip_encoder, DST_IP_ENCODER_FILE)
    print(f"Encoders saved to {SRC_IP_ENCODER_FILE} and {DST_IP_ENCODER_FILE}")

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    isolation_forest = IsolationForest(n_estimators=100, contamination=0.04, random_state=42)
    isolation_forest.fit(X_train)

    joblib.dump(isolation_forest, MODEL_FILE)
    print(f"Model saved to {MODEL_FILE}")

    y_pred = isolation_forest.predict(X_test)
    y_pred = [1 if pred == -1 else 0 for pred in y_pred]

    print("Classification Report:")
    print(classification_report(y_test, y_pred))
    print(f"ROC-AUC Score: {roc_auc_score(y_test, y_pred):.2f}")


if __name__ == "__main__":
    main()
