
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from datetime import datetime, timezone
from .db import Base

class APIMetric(Base):
    __tablename__ = "api_metrics"

    id = Column(Integer, primary_key=True)
    api_name = Column(String)
    endpoint = Column(String)
    response_time_ms = Column(Float)
    status_code = Column(Integer)
    payload_size = Column(Integer)
    success = Column(Boolean)
    timestamp = Column(DateTime, default=datetime.now(timezone.utc))
