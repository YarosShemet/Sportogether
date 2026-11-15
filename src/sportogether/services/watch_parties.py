from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from threading import Lock

from sportogether.domain.errors import NotFoundError, WatchPartyFullError
from sportogether.domain.geo import GeoPoint, haversine_km
from sportogether.domain.models import Sport, Venue, WatchParty
from sportogether.repositories.base import VenueRepository, WatchPartyRepository

Clock = Callable[[], datetime]

# shortcut: guards one process only, switch to SELECT ... FOR UPDATE with Postgres or >1 worker.
_join_lock = Lock()


def utc_now() -> datetime:
    return datetime.now(UTC)


@dataclass(frozen=True)
class NearbyWatchParty:
    party: WatchParty
    venue: Venue
    distance_km: float


class WatchPartyService:
    # The clock is injected so tests can freeze "now" instead of patching datetime.
    def __init__(
        self,
        parties: WatchPartyRepository,
        venues: VenueRepository,
        clock: Clock = utc_now,
    ) -> None:
        self._parties = parties
        self._venues = venues
        self._clock = clock

    def create(self, party: WatchParty) -> WatchParty:
        if self._venues.get(party.venue_id) is None:
            raise NotFoundError("Venue", party.venue_id)
        return self._parties.add(party)

    def search_nearby(
        self, origin: GeoPoint, radius_km: float, sport: Sport | None = None
    ) -> list[NearbyWatchParty]:
        upcoming = self._parties.list_upcoming(after=self._clock(), sport=sport)
        venues = self._venues.get_many({p.venue_id for p in upcoming})

        results = []
        for party in upcoming:
            venue = venues[party.venue_id]
            distance = haversine_km(origin, venue.location)
            if distance <= radius_km:
                results.append(NearbyWatchParty(party, venue, round(distance, 2)))
        return sorted(results, key=lambda r: (r.distance_km, r.party.starts_at))

    def join(self, party_id: int, display_name: str) -> WatchParty:
        with _join_lock:  # the capacity check and the insert must not interleave
            party = self._parties.get(party_id)
            if party is None:
                raise NotFoundError("Watch party", party_id)
            if party.is_full:
                raise WatchPartyFullError(party_id)
            return self._parties.add_attendee(party_id, display_name)
