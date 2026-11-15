"""API tests without a database: swap the real service for one built on fakes."""

from datetime import UTC, datetime, timedelta

from fastapi import FastAPI
from fastapi.testclient import TestClient

from sportogether.api.deps import get_watch_party_service
from sportogether.domain.models import Sport, Venue, WatchParty
from sportogether.services.watch_parties import WatchPartyService
from tests.fakes import InMemoryVenueRepository, InMemoryWatchPartyRepository


def test_full_party_maps_to_409(app: FastAPI) -> None:
    venues = InMemoryVenueRepository()
    parties = InMemoryWatchPartyRepository()
    venue = venues.add(Venue(name="Pub", address="Main 1", latitude=0, longitude=0))
    party = parties.add(
        WatchParty(
            venue_id=venue.id,
            sport=Sport.MMA,
            title="UFC night",
            starts_at=datetime.now(UTC) + timedelta(days=1),
            capacity=1,
            attendees=["Ann"],
        )
    )
    app.dependency_overrides[get_watch_party_service] = lambda: WatchPartyService(parties, venues)

    response = TestClient(app).post(f"/watch-parties/{party.id}/join", json={"display_name": "Bob"})

    assert response.status_code == 409
    assert response.json() == {"detail": f"Watch party {party.id} is full"}
