"""Shared fixtures. pytest finds this file automatically; no imports needed in tests."""

from collections.abc import Callable, Iterator
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from sportogether.config import Settings
from sportogether.main import create_app

Json = dict[str, Any]


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark tests by folder, so `pytest -m unit` / `pytest -m integration` work."""
    for item in items:
        if "integration" in item.path.parts:
            item.add_marker(pytest.mark.integration)
        elif "unit" in item.path.parts:
            item.add_marker(pytest.mark.unit)


@pytest.fixture
def app() -> FastAPI:
    # Fresh in-memory database for every test: no state leaks between tests.
    return create_app(Settings(database_url="sqlite://"))


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def create_venue(client: TestClient) -> Callable[..., Json]:
    """Factory fixture: call it as many times as a test needs."""

    def _create(**overrides: Any) -> Json:
        payload = {
            "name": "The Corner Pub",
            "address": "Nowy Swiat 1, Warsaw",
            "latitude": 52.2297,
            "longitude": 21.0122,
        } | overrides
        response = client.post("/venues", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _create


@pytest.fixture
def create_party(client: TestClient) -> Callable[..., Json]:
    def _create(venue_id: int, **overrides: Any) -> Json:
        payload = {
            "venue_id": venue_id,
            "sport": "football",
            "title": "Arsenal vs Chelsea",
            "starts_at": (datetime.now(UTC) + timedelta(days=1)).isoformat(),
            "capacity": 10,
        } | overrides
        response = client.post("/watch-parties", json=payload)
        assert response.status_code == 201, response.text
        return response.json()

    return _create
