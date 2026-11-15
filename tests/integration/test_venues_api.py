import pytest
from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_list_sports(client: TestClient) -> None:
    sports = client.get("/sports").json()

    assert "football" in sports
    assert "formula_1" in sports


def test_create_and_get_venue(client: TestClient, create_venue) -> None:
    created = create_venue(name="Bar Sportowy")

    response = client.get(f"/venues/{created['id']}")

    assert response.status_code == 200
    assert response.json() == created
    assert created["name"] == "Bar Sportowy"


def test_get_missing_venue_returns_404(client: TestClient) -> None:
    response = client.get("/venues/999")

    assert response.status_code == 404
    assert response.json() == {"detail": "Venue 999 not found"}


@pytest.mark.parametrize(
    "bad_field",
    [{"latitude": 91}, {"longitude": -181}, {"name": ""}],
)
def test_create_venue_validates_input(client: TestClient, bad_field: dict) -> None:
    payload = {"name": "Pub", "address": "Main 1", "latitude": 0, "longitude": 0} | bad_field

    assert client.post("/venues", json=payload).status_code == 422
