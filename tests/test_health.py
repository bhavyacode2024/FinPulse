from fastapi.testclient import TestClient

from app.main import app
from app.schemas import DataProvenance, ValidationResult

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["app_name"] == "FinPulse"
    assert "timestamp" in body


def test_base_schemas():
    assert ValidationResult(passed=True).issues == []
    assert DataProvenance.SYNTHETIC.value == "synthetic"
