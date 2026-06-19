import pandas as pd

# Load the anomaly log without headers and assign column names
anomaly_log = pd.read_csv("anomalies.csv", header=None, names=["packet_size", "protocol", "src_ip", "dst_ip", "time_interval"])

# Filters based on simulator anomalies

# Invalid IPs: Check for unusual patterns in IPs
invalid_ips = anomaly_log[
    (anomaly_log['src_ip'].str.match(r'\d+\.\d+\.\d+\.\d+', na=False) == False) |  # Non-numeric IPs
    (anomaly_log['dst_ip'].str.match(r'\d+\.\d+\.\d+\.\d+', na=False) == False)
]

# Unusual Protocols: Include a range of unusual protocol numbers
unusual_protocols = anomaly_log[
    anomaly_log['protocol'].isin([254, 255, 99])  # Add other unusual protocols here
]

# Abnormal Packet Sizes: Extend the range for detection
abnormal_packet_sizes = anomaly_log[
    (anomaly_log['packet_size'] >= 65000) |  # Extremely large packets
    (anomaly_log['packet_size'] < 10)       # Extremely small packets
]

# High-Frequency Packets: Ensure time_interval matches simulation
high_frequency_packets = anomaly_log[
    anomaly_log['time_interval'] <= 0.001  # Adjust based on simulator behavior
]

# Print results
print("Invalid IPs:\n", invalid_ips)
print("\nUnusual Protocols:\n", unusual_protocols)
print("\nAbnormal Packet Sizes:\n", abnormal_packet_sizes)
print("\nHigh-Frequency Packets:\n", high_frequency_packets)