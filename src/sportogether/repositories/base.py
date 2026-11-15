"""Storage contracts (Dependency Inversion + Interface Segregation).

Services depend on these Protocols, never on SQLAlchemy. Any class with the
same methods fits: the SQL repos in production, in-memory fakes in tests.
"""

from collections.abc import Iterable
from datetime import datetime
from typing import Protocol

from sportogether.domain.models import Sport, Venue, WatchParty


class VenueRepository(Protocol):
    def add(self, venue: Venue) -> Venue: ...

    def get(self, venue_id: int) -> Venue | None: ...

    def get_many(self, venue_ids: Iterable[int]) -> dict[int, Venue]: ...


class WatchPartyRepository(Protocol):
    def add(self, party: WatchParty) -> WatchParty: ...

    def get(self, party_id: int) -> WatchParty | None: ...

    def list_upcoming(self, after: datetime, sport: Sport | None = None) -> list[WatchParty]: ...

    def add_attendee(self, party_id: int, display_name: str) -> WatchParty: ...
