from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import date
import models, schemas
from database import get_db
from rate_limiter import limiter

router = APIRouter(
    prefix="/api/indicators",
    tags=["indicators"],
)

@router.get("/", response_model=List[schemas.IndicatorBase])
@limiter.limit("100/minute")
def get_indicators(request: Request, db: Session = Depends(get_db)):
    """Get all available indicators"""
    indicators = db.query(models.Indicator).all()
    return indicators

@router.get("/{indicator_id}/data", response_model=schemas.IndicatorResponse)
@limiter.limit("100/minute")
def get_indicator_data(
    request: Request,
    indicator_id: str,
    start_date: Optional[date] = Query(None, description="Filter data from this date (YYYY-MM-DD)"),
    end_date: Optional[date] = Query(None, description="Filter data up to this date (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Get data for a specific indicator with optional date filtering"""
    indicator = db.query(models.Indicator).filter(models.Indicator.id == indicator_id).first()
    if not indicator:
        raise HTTPException(status_code=404, detail=f"Indicator {indicator_id} not found")

    query = db.query(models.IndicatorData).filter(models.IndicatorData.indicator_id == indicator_id)
    
    if start_date:
        query = query.filter(models.IndicatorData.date >= start_date)
    if end_date:
        query = query.filter(models.IndicatorData.date <= end_date)
        
    data = query.order_by(models.IndicatorData.date.asc()).all()
    
    return schemas.IndicatorResponse(
        indicator=indicator,
        data=data
    )

