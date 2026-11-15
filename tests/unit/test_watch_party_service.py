from datetime import UTC, datetime, timedelta

import pytest

from sportogether.domain.errors import NotFoundError, WatchPartyFullError
from sportogether.domain.geo import GeoPoint
from sportogether.domain.models import Sport, Venue, WatchParty
from sportogether.services.watch_parties import WatchPartyService
from tests.fakes import InMemoryVenueRepository, InMemoryWatchPartyRepository

NOW = datetime(2026, 11, 15, 18, 0, tzinfo=UTC)
WARSAW_CENTRE = GeoPoint(52.2297, 21.0122)


@pytest.fixture
def venues() -> InMemoryVenueRepository:
    return InMemoryVenueRepository()


@pytest.fixture
def service(venues: InMemoryVenueRepository) -> WatchPartyService:
    return WatchPartyService(InMemoryWatchPartyRepository(), venues, clock=lambda: NOW)


def add_venue(venues: InMemoryVenueRepository, name: str, lat: float, lon: float) -> Venue:
    return venues.add(Venue(name=name, address=f"{name} street", latitude=lat, longitude=lon))


def add_party(
    service: WatchPartyService,
    venue: Venue,
    *,
    sport: Sport = Sport.FOOTBALL,
    starts_in: timedelta = timedelta(hours=2),
    capacity: int = 10,
) -> WatchParty:
    assert venue.id is not None
    return service.create(
        WatchParty(
            venue_id=venue.id,
            sport=sport,
            title=f"{sport} at {venue.name}",
            starts_at=NOW + starts_in,
            capacity=capacity,
        )
    )


def test_create_rejects_unknown_venue(service: WatchPartyService) -> None:
    party = WatchParty(venue_id=999, sport=Sport.MMA, title="UFC", starts_at=NOW, capacity=5)

    with pytest.raises(NotFoundError, match="Venue 999"):
        service.create(party)


def test_search_keeps_only_parties_within_radius(service, venues) -> None:
    near = add_venue(venues, "Near", 52.2319, 21.0067)  # ~0.5 km from centre
    far = add_venue(venues, "Far", 50.0647, 19.9450)  # Krakow, ~250 km
    add_party(service, near)
    add_party(service, far)

    results = service.search_nearby(WARSAW_CENTRE, radius_km=5)

    assert [r.venue.name for r in results] == ["Near"]
    assert results[0].distance_km < 1


def test_search_sorts_by_distance(service, venues) -> None:
    further = add_venue(venues, "Further", 52.2500, 21.0000)
    closer = add_venue(venues, "Closer", 52.2300, 21.0120)
    add_party(service, further)
    add_party(service, closer)

    results = service.search_nearby(WARSAW_CENTRE, radius_km=10)

    assert [r.venue.name for r in results] == ["Closer", "Further"]


def test_search_filters_by_sport(service, venues) -> None:
    pub = add_venue(venues, "Pub", 52.2297, 21.0122)
    add_party(service, pub, sport=Sport.FOOTBALL)
    add_party(service, pub, sport=Sport.HOCKEY)

    results = service.search_nearby(WARSAW_CENTRE, radius_km=1, sport=Sport.HOCKEY)

    assert [r.party.sport for r in results] == [Sport.HOCKEY]


def test_search_skips_parties_that_already_started(service, venues) -> None:
    pub = add_venue(venues, "Pub", 52.2297, 21.0122)
    add_party(service, pub, starts_in=timedelta(hours=-1))

    assert service.search_nearby(WARSAW_CENTRE, radius_km=1) == []


def test_join_adds_attendee(service, venues) -> None:
    party = add_party(service, add_venue(venues, "Pub", 52.2297, 21.0122), capacity=2)

    joined = service.join(party.id, "Ann")

    assert joined.attendees == ["Ann"]
    assert joined.spots_left == 1


def test_join_full_party_raises(service, venues) -> None:
    party = add_party(service, add_venue(venues, "Pub", 52.2297, 21.0122), capacity=1)
    service.join(party.id, "Ann")

    with pytest.raises(WatchPartyFullError):
        service.join(party.id, "Bob")


def test_join_unknown_party_raises(service: WatchPartyService) -> None:
    with pytest.raises(NotFoundError, match="Watch party 42"):
        service.join(42, "Ann")
