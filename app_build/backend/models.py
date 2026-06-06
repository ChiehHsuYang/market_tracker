from sqlalchemy import Column, String, Numeric, Date, TIMESTAMP, ForeignKey
from database import Base
import datetime

class Indicator(Base):
    __tablename__ = "indicators"

    id = Column(String(50), primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    frequency = Column(String(50))
    source = Column(String(100))
    description = Column(String)

class IndicatorData(Base):
    __tablename__ = "indicator_data"

    indicator_id = Column(String(50), ForeignKey("indicators.id"), primary_key=True)
    date = Column(Date, primary_key=True)
    value = Column(Numeric)
    updated_at = Column(TIMESTAMP(timezone=True), default=lambda: datetime.datetime.now(datetime.timezone.utc))
