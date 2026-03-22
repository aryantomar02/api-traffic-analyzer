
import json, time, requests
from database.db import SessionLocal, engine
from database.models import APIMetric, Base
from alerts.alert_manager import check_alerts

Base.metadata.create_all(bind=engine)

def collect_api_data():
    with open("config/apis.json") as f:
        apis = json.load(f)

    session = SessionLocal()

    for api in apis:
        start = time.time()
        try:
            r = requests.get(api["url"], timeout=5)
            latency = (time.time() - start) * 1000
            status = r.status_code
            success = 200 <= status < 300
            size = len(r.content)
        except:
            latency = (time.time() - start) * 1000
            status = 0
            success = False
            size = 0

        session.add(APIMetric(
            api_name=api["name"],
            endpoint=api["url"],
            response_time_ms=latency,
            status_code=status,
            payload_size=size,
            success=success
        ))

        check_alerts(api["name"], latency, status, api["latency_threshold_ms"])
        print(f"{api['name']} -> {latency:.2f} ms | {status}")

    session.commit()
    session.close()
