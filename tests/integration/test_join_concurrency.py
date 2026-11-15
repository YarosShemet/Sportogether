from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi.testclient import TestClient

from sportogether.config import Settings
from sportogether.main import create_app


def test_simultaneous_joins_never_overbook(tmp_path: Path) -> None:
    # A real file DB: the shared in-memory test DB is one connection and can't take parallel use.
    client = TestClient(create_app(Settings(database_url=f"sqlite:///{tmp_path / 'race.db'}")))
    venue = client.post(
        "/venues", json={"name": "Pub", "address": "Main 1", "latitude": 0, "longitude": 0}
    ).json()
    party = client.post(
        "/watch-parties",
        json={
            "venue_id": venue["id"],
            "sport": "mma",
            "title": "UFC night",
            "starts_at": "2099-01-01T20:00:00+00:00",
            "capacity": 1,
        },
    ).json()

    def join(i: int) -> int:
        url = f"/watch-parties/{party['id']}/join"
        return client.post(url, json={"display_name": f"fan{i}"}).status_code

    with ThreadPoolExecutor(max_workers=20) as pool:
        codes = list(pool.map(join, range(20)))

    assert codes.count(200) == 1
    assert codes.count(409) == 19
