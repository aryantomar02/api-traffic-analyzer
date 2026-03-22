
import time
from collector.api_collector import collect_api_data

if __name__ == "__main__":
    print("API Monitoring Started")
    while True:
        collect_api_data()
        time.sleep(2)
