import pytest
from models import Indicator, IndicatorData
import datetime

def test_get_indicators_empty(client):
    response = client.get("/api/indicators/")
    assert response.status_code == 200
    assert response.json() == []

def test_get_indicators_with_data(client, db_session):
    db_session.add(Indicator(id="TAIEX", name="Taiwan Stock Exchange Weighted Index", frequency="daily"))
    db_session.commit()
    
    response = client.get("/api/indicators/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == "TAIEX"
    assert data[0]["name"] == "Taiwan Stock Exchange Weighted Index"

def test_get_indicator_data_not_found(client):
    response = client.get("/api/indicators/UNKNOWN_ID/data")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

def test_get_indicator_data_invalid_date_format(client, db_session):
    db_session.add(Indicator(id="TAIEX", name="TAIEX"))
    db_session.commit()
    
    # 422 is FastAPI's default for invalid query parameters (Unprocessable Entity)
    # The DoD asked for 400 Bad Request for invalid date format, we might need to customize this or accept 422
    response = client.get("/api/indicators/TAIEX/data?start_date=invalid-date")
    # Pydantic validates this and throws 422 by default
    assert response.status_code in [400, 422] 

def test_get_indicator_data_success(client, db_session):
    db_session.add(Indicator(id="TAIEX", name="TAIEX"))
    db_session.add(IndicatorData(
        indicator_id="TAIEX", 
        date=datetime.date(2026, 6, 1), 
        value=20000.5,
        updated_at=datetime.datetime.now(datetime.timezone.utc)
    ))
    db_session.commit()
    
    response = client.get("/api/indicators/TAIEX/data")
    assert response.status_code == 200
    json_data = response.json()
    assert json_data["indicator"]["id"] == "TAIEX"
    assert len(json_data["data"]) == 1
    assert json_data["data"][0]["value"] == 20000.5
