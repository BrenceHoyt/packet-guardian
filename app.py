from pathlib import Path
import subprocess
import sys

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
SOCKET_SERVER_SCRIPT = BASE_DIR / "src" / "packet_guardian" / "packet_data_server.py"
ANOMALIES_FILE = BASE_DIR / "data" / "processed" / "anomalies.csv"
NETWORK_TRAFFIC_FILE = BASE_DIR / "data" / "raw" / "network_traffic.csv"
CLEANING_SCRIPT = BASE_DIR / "src" / "packet_guardian" / "data_cleaner.py"

socket_server_process = None
socket_server_output = None
socket_server_mode = "realtime"


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/controls")
def controls():
    return render_template("controls.html")


@app.route("/feed")
def feed():
    return render_template("feed.html")


@app.route("/start_socket_server", methods=["POST"])
def start_socket_server():
    global socket_server_process, socket_server_mode, socket_server_output
    if socket_server_process is None:
        socket_server_process = subprocess.Popen(
            [sys.executable, str(SOCKET_SERVER_SCRIPT), socket_server_mode],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
        )
        socket_server_output = socket_server_process.stdout
        return jsonify({"message": f"Socket server started in {socket_server_mode} mode."})
    return jsonify({"message": "Socket server is already running."})


@app.route("/stop_socket_server", methods=["POST"])
def stop_socket_server():
    global socket_server_process, socket_server_output
    if socket_server_process is not None:
        socket_server_process.terminate()
        socket_server_process.wait()
        socket_server_process = None
        socket_server_output = None
        return jsonify({"message": "Socket server stopped."})
    return jsonify({"message": "Socket server is not running."})


@app.route("/switch_socket_server_mode", methods=["POST"])
def switch_socket_server_mode():
    global socket_server_mode
    new_mode = request.form.get("mode") or request.json.get("mode") if request.is_json else None
    if new_mode in ["collection", "realtime"]:
        socket_server_mode = new_mode
        return jsonify({"message": f"Socket server mode switched to {socket_server_mode}."})
    return jsonify({"error": "Invalid mode. Use 'collection' or 'realtime'."}), 400


@app.route("/clear_anomalies", methods=["POST"])
def clear_anomalies():
    ANOMALIES_FILE.parent.mkdir(parents=True, exist_ok=True)
    ANOMALIES_FILE.write_text("")
    return jsonify({"message": "Anomalies file cleared."})


@app.route("/clear_network_traffic", methods=["POST"])
def clear_network_traffic():
    NETWORK_TRAFFIC_FILE.parent.mkdir(parents=True, exist_ok=True)
    NETWORK_TRAFFIC_FILE.write_text("")
    return jsonify({"message": "Network traffic file cleared."})


@app.route("/run_cleaning_script", methods=["POST"])
def run_cleaning_script():
    try:
        result = subprocess.run(
            [sys.executable, str(CLEANING_SCRIPT)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        if result.returncode == 0:
            return jsonify({"message": "Cleaning script ran successfully.", "output": result.stdout})
        return jsonify({"error": "Cleaning script failed.", "output": result.stderr}), 500
    except Exception as exc:
        return jsonify({"error": f"An error occurred while running the cleaning script: {exc}"}), 500


@app.route("/real_time_feed", methods=["GET"])
def real_time_feed():
    global socket_server_output
    if socket_server_output is None:
        return jsonify({"error": "Socket server is not running."}), 400

    try:
        lines = []
        for _ in range(10):
            line = socket_server_output.readline()
            if line:
                lines.append(line.strip())
        return jsonify({"data": lines})
    except Exception as exc:
        return jsonify({"error": f"Failed to fetch live feed: {exc}"}), 500


@app.route("/shutdown", methods=["POST"])
def shutdown():
    global socket_server_process, socket_server_output
    if socket_server_process is not None:
        socket_server_process.terminate()
        socket_server_process.wait()
        socket_server_process = None
        socket_server_output = None
    return jsonify({"message": "All processes stopped gracefully."})


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
