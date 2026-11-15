"""Domain objects. Plain dataclasses: no FastAPI, no SQLAlchemy."""

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum

from sportogether.domain.geo import GeoPoint


class Sport(StrEnum):
    FOOTBALL = "football"
    BASKETBALL = "basketball"
    HOCKEY = "hockey"
    TENNIS = "tennis"
    VOLLEYBALL = "volleyball"
    FORMULA_1 = "formula_1"
    MMA = "mma"


@dataclass
class Venue:
    name: str
    address: str
    latitude: float
    longitude: float
    id: int | None = None

    @property
    def location(self) -> GeoPoint:
        return GeoPoint(self.latitude, self.longitude)


@dataclass
class WatchParty:
    venue_id: int
    sport: Sport
    title: str
    starts_at: datetime
    capacity: int
    attendees: list[str] = field(default_factory=list)
    id: int | None = None

    @property
    def attendees_count(self) -> int:
        return len(self.attendees)

    @property
    def spots_left(self) -> int:
        return self.capacity - self.attendees_count

    @property
    def is_full(self) -> bool:
        return self.spots_left <= 0
