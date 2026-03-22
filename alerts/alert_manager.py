
def check_alerts(name, latency, status, threshold):
    if latency > threshold:
        print(f"ALERT: {name} latency high -> {latency:.2f} ms")
    if status >= 400 or status == 0:
        print(f"ALERT: {name} returned status {status}")
