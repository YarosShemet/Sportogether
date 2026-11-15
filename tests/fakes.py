"""In-memory repositories. They satisfy the same Protocols as the SQL ones,
so services can be unit tested without a database (Liskov substitution)."""

from collections.abc import Iterable
from dataclasses import replace
from datetime import datetime

from sportogether.domain.models import Sport, Venue, WatchParty


class InMemoryVenueRepository:
    def __init__(self) -> None:
        self._items: dict[int, Venue] = {}

    def add(self, venue: Venue) -> Venue:
        stored = replace(venue, id=len(self._items) + 1)
        self._items[stored.id] = stored
        return stored

    def get(self, venue_id: int) -> Venue | None:
        return self._items.get(venue_id)

    def get_many(self, venue_ids: Iterable[int]) -> dict[int, Venue]:
        return {i: self._items[i] for i in venue_ids if i in self._items}


class InMemoryWatchPartyRepository:
    def __init__(self) -> None:
        self._items: dict[int, WatchParty] = {}

    def add(self, party: WatchParty) -> WatchParty:
        stored = replace(party, id=len(self._items) + 1, attendees=list(party.attendees))
        self._items[stored.id] = stored
        return stored

    def get(self, party_id: int) -> WatchParty | None:
        return self._items.get(party_id)

    def list_upcoming(self, after: datetime, sport: Sport | None = None) -> list[WatchParty]:
        matches = [
            p
            for p in self._items.values()
            if p.starts_at > after and (sport is None or p.sport == sport)
        ]
        return sorted(matches, key=lambda p: p.starts_at)

    def add_attendee(self, party_id: int, display_name: str) -> WatchParty:
        party = self._items[party_id]
        party.attendees.append(display_name)
        return party
