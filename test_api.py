import pytest
from fastapi.testclient import TestClient
from app.main import app

def test_health_check():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}

def test_predict_high_risk():
    with TestClient(app) as client:
        payload = {
          "team_size": 5,
          "dev_exp_index": 2.0,
          "deadline_days": 14,
          "feature_count": 45,
          "api_deps": 12,
          "tech_stack_match": 0.1
        }
        response = client.post("/predict-risk", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "risk_percentage" in data
        assert data["risk_percentage"] > 60.0
        assert data["mitigation_plan"] is not None
        assert len(data["mitigation_plan"]) == 3

def test_predict_low_risk():
    with TestClient(app) as client:
        payload = {
          "team_size": 15,
          "dev_exp_index": 9.5,
          "deadline_days": 180,
          "feature_count": 10,
          "api_deps": 2,
          "tech_stack_match": 0.95
        }
        response = client.post("/predict-risk", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "risk_percentage" in data
        assert data["risk_percentage"] <= 60.0
        assert data["mitigation_plan"] is None
