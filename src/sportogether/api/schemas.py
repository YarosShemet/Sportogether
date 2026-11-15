"""HTTP request/response shapes. Validation of user input lives here."""

from datetime import UTC, datetime

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from sportogether.domain.models import Sport, Venue, WatchParty
from sportogether.services.watch_parties import NearbyWatchParty


class VenueIn(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    address: str = Field(min_length=1, max_length=300)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)

    def to_domain(self) -> Venue:
        return Venue(**self.model_dump())


class VenueOut(VenueIn):
    model_config = ConfigDict(from_attributes=True)

    id: int


class WatchPartyIn(BaseModel):
    venue_id: int
    sport: Sport
    title: str = Field(min_length=1, max_length=200)
    starts_at: AwareDatetime  # timezone required, e.g. "2026-12-01T20:00:00+01:00"
    capacity: int = Field(gt=0, le=1000)

    def to_domain(self) -> WatchParty:
        return WatchParty(**self.model_dump() | {"starts_at": self.starts_at.astimezone(UTC)})


class WatchPartyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    venue_id: int
    sport: Sport
    title: str
    starts_at: datetime
    capacity: int
    attendees_count: int
    spots_left: int


class NearbyWatchPartyOut(WatchPartyOut):
    venue: VenueOut
    distance_km: float

    @classmethod
    def from_result(cls, result: NearbyWatchParty) -> "NearbyWatchPartyOut":
        party = WatchPartyOut.model_validate(result.party)
        return cls(
            **party.model_dump(),
            venue=VenueOut.model_validate(result.venue),
            distance_km=result.distance_km,
        )


class JoinIn(BaseModel):
    display_name: str = Field(min_length=1, max_length=50)
