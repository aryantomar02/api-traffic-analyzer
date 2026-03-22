from sqlalchemy import func
from database.db import SessionLocal
from database.models import APIMetric

def analyze():
    session = SessionLocal()

    latencies = session.query(APIMetric.response_time_ms).all()
    latencies = sorted([x[0] for x in latencies])

    total = len(latencies)

    if total == 0:
        return {
            "avg_latency": 0,
            "p95_latency": 0,
            "error_rate": 0
        }

    avg_latency = sum(latencies) / total

    # Proper p95
    index_95 = int(0.95 * total) - 1
    p95_latency = latencies[index_95]

    failures = session.query(APIMetric).filter(APIMetric.success == False).count()
    error_rate = (failures / total) * 100

    session.close()

    return {
        "avg_latency": avg_latency,
        "p95_latency": p95_latency,
        "error_rate": error_rate
    }