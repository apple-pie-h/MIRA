import sys
import os
from fastapi.testclient import TestClient

# Add backend folder to python path
sys.path.append(os.path.abspath(os.path.dirname(os.path.dirname(__file__))))

from app.main import app

client = TestClient(app)

def test_list_all_advisors():
    response = client.get("/api/v1/advisor/")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 10
    
    # Verify sorting: highest rating first, then experience
    ratings = [item["rating"] for item in data]
    assert ratings == sorted(ratings, reverse=True)


def test_filter_advisor_by_district():
    response = client.get("/api/v1/advisor/?district=Pokhara")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    for item in data:
        assert item["district"].lower() == "pokhara"


def test_filter_advisor_by_language():
    response = client.get("/api/v1/advisor/?language=Newari")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["name"] == "Adv. Ramesh Bajracharya"


def test_filter_advisor_by_mode():
    response = client.get("/api/v1/advisor/?mode=Online")
    assert response.status_code == 200
    data = response.json()
    # At least some advisors should offer online mode
    assert len(data) > 0
    for item in data:
        assert "Online" in item["consultation_mode"]
