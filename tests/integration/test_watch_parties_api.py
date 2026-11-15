from fastapi.testclient import TestClient

WARSAW = {"lat": 52.2297, "lon": 21.0122}


def test_full_flow_create_search_join(client: TestClient, create_venue, create_party) -> None:
    venue = create_venue()
    party = create_party(venue["id"], capacity=2)

    found = client.get("/watch-parties", params=WARSAW | {"sport": "football"}).json()
    assert [p["id"] for p in found] == [party["id"]]
    assert found[0]["venue"]["name"] == venue["name"]
    assert found[0]["distance_km"] == 0

    joined = client.post(f"/watch-parties/{party['id']}/join", json={"display_name": "Ann"})
    assert joined.status_code == 200
    assert joined.json()["spots_left"] == 1

    client.post(f"/watch-parties/{party['id']}/join", json={"display_name": "Bob"})
    full = client.post(f"/watch-parties/{party['id']}/join", json={"display_name": "Cid"})
    assert full.status_code == 409


def test_search_respects_radius_and_sport(client: TestClient, create_venue, create_party) -> None:
    near = create_venue(name="Near")
    krakow = create_venue(name="Krakow pub", latitude=50.0647, longitude=19.9450)
    create_party(near["id"], sport="hockey")
    create_party(krakow["id"], sport="hockey")
    create_party(near["id"], sport="tennis")

    found = client.get("/watch-parties", params=WARSAW | {"sport": "hockey", "radius_km": 5})

    assert [(p["venue"]["name"], p["sport"]) for p in found.json()] == [("Near", "hockey")]


def test_create_party_for_missing_venue_returns_404(client: TestClient, create_party) -> None:
    response = client.post(
        "/watch-parties",
        json={
            "venue_id": 999,
            "sport": "football",
            "title": "Derby",
            "starts_at": "2030-01-01T20:00:00+00:00",
            "capacity": 5,
        },
    )

    assert response.status_code == 404


def test_starts_at_must_have_timezone(client: TestClient, create_venue) -> None:
    venue = create_venue()
    response = client.post(
        "/watch-parties",
        json={
            "venue_id": venue["id"],
            "sport": "football",
            "title": "Derby",
            "starts_at": "2030-01-01T20:00:00",
            "capacity": 5,
        },
    )

    assert response.status_code == 422


def test_join_missing_party_returns_404(client: TestClient) -> None:
    response = client.post("/watch-parties/999/join", json={"display_name": "Ann"})

    assert response.status_code == 404


def test_search_requires_location(client: TestClient) -> None:
    assert client.get("/watch-parties").status_code == 422
