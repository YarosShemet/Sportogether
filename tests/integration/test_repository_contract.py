"""One set of tests, run against every repository implementation.

If the fake and the SQL repo behave the same here, unit tests that use the
fake are trustworthy (Liskov substitution in practice).
"""

from collections.abc import Iterator
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy.orm import Session

from sportogether.db import make_engine
from sportogether.domain.models import Sport, Venue, WatchParty
from sportogether.repositories.base import VenueRepository, WatchPartyRepository
from sportogether.repositories.sql import Base, SqlVenueRepository, SqlWatchPartyRepository
from tests.fakes import InMemoryVenueRepository, InMemoryWatchPartyRepository

NOW = datetime(2026, 11, 15, 18, 0, tzinfo=UTC)
Repos = tuple[VenueRepository, WatchPartyRepository]


@pytest.fixture(params=["in_memory", "sql"])
def repos(request: pytest.FixtureRequest) -> Iterator[Repos]:
    if request.param == "in_memory":
        yield InMemoryVenueRepository(), InMemoryWatchPartyRepository()
        return
    engine = make_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine, expire_on_commit=False) as session:
        yield SqlVenueRepository(session), SqlWatchPartyRepository(session)
    engine.dispose()


def make_venue(venues: VenueRepository, name: str = "Pub") -> Venue:
    return venues.add(Venue(name=name, address="Main 1", latitude=52.0, longitude=21.0))


def make_party(parties: WatchPartyRepository, venue: Venue, **overrides) -> WatchParty:
    fields = {
        "venue_id": venue.id,
        "sport": Sport.FOOTBALL,
        "title": "Derby",
        "starts_at": NOW + timedelta(hours=1),
        "capacity": 3,
    } | overrides
    return parties.add(WatchParty(**fields))


def test_venue_round_trip(repos: Repos) -> None:
    venues, _ = repos
    venue = make_venue(venues)

    assert venue.id is not None
    assert venues.get(venue.id) == venue
    assert venues.get(999) is None


def test_get_many_ignores_unknown_ids(repos: Repos) -> None:
    venues, _ = repos
    a, b = make_venue(venues, "A"), make_venue(venues, "B")

    assert venues.get_many([a.id, b.id, 999]) == {a.id: a, b.id: b}


def test_party_round_trip_keeps_utc_time(repos: Repos) -> None:
    venues, parties = repos
    party = make_party(parties, make_venue(venues))

    stored = parties.get(party.id)

    assert stored == party
    assert stored.starts_at == NOW + timedelta(hours=1)
    assert stored.starts_at.tzinfo is not None
    assert parties.get(999) is None


def test_list_upcoming_filters_and_sorts(repos: Repos) -> None:
    venues, parties = repos
    venue = make_venue(venues)
    later = make_party(parties, venue, title="later", starts_at=NOW + timedelta(hours=5))
    sooner = make_party(parties, venue, title="sooner", starts_at=NOW + timedelta(hours=1))
    make_party(parties, venue, title="past", starts_at=NOW - timedelta(hours=1))
    make_party(parties, venue, title="tennis", sport=Sport.TENNIS)

    upcoming = parties.list_upcoming(after=NOW, sport=Sport.FOOTBALL)

    assert [p.title for p in upcoming] == [sooner.title, later.title]


def test_add_attendee_persists(repos: Repos) -> None:
    venues, parties = repos
    party = make_party(parties, make_venue(venues))

    parties.add_attendee(party.id, "Ann")
    parties.add_attendee(party.id, "Bob")

    assert parties.get(party.id).attendees == ["Ann", "Bob"]
