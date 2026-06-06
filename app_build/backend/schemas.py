from pydantic import BaseModel
from datetime import date, datetime
from typing import Optional

class IndicatorBase(BaseModel):
    id: str
    name: str
    frequency: Optional[str] = None
    source: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True

class IndicatorDataPoint(BaseModel):
    date: date
    value: Optional[float] = None
    updated_at: datetime

    class Config:
        from_attributes = True

class IndicatorResponse(BaseModel):
    indicator: IndicatorBase
    data: list[IndicatorDataPoint]
