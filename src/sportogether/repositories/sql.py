"""SQLAlchemy implementation of the repository Protocols."""

from collections.abc import Iterable
from datetime import UTC, datetime

from sqlalchemy import DateTime, ForeignKey, String, select
from sqlalchemy.engine import Dialect
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, relationship
from sqlalchemy.types import TypeDecorator

from sportogether.domain.models import Sport, Venue, WatchParty


class UTCDateTime(TypeDecorator[datetime]):
    """SQLite drops timezones, so store naive UTC and hand back aware UTC."""

    impl = DateTime
    cache_ok = True

    def process_bind_param(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return None if value is None else value.astimezone(UTC).replace(tzinfo=None)

    def process_result_value(self, value: datetime | None, dialect: Dialect) -> datetime | None:
        return None if value is None else value.replace(tzinfo=UTC)


class Base(DeclarativeBase):
    pass


class VenueRow(Base):
    __tablename__ = "venues"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200))
    address: Mapped[str] = mapped_column(String(300))
    latitude: Mapped[float]
    longitude: Mapped[float]


class AttendeeRow(Base):
    __tablename__ = "attendees"

    id: Mapped[int] = mapped_column(primary_key=True)
    watch_party_id: Mapped[int] = mapped_column(ForeignKey("watch_parties.id"))
    display_name: Mapped[str] = mapped_column(String(50))


class WatchPartyRow(Base):
    __tablename__ = "watch_parties"

    id: Mapped[int] = mapped_column(primary_key=True)
    venue_id: Mapped[int] = mapped_column(ForeignKey("venues.id"))
    sport: Mapped[str] = mapped_column(String(30), index=True)
    title: Mapped[str] = mapped_column(String(200))
    starts_at: Mapped[datetime] = mapped_column(UTCDateTime, index=True)
    capacity: Mapped[int]
    attendees: Mapped[list[AttendeeRow]] = relationship(
        lazy="selectin", cascade="all, delete-orphan", order_by=AttendeeRow.id
    )


def _venue_to_domain(row: VenueRow) -> Venue:
    return Venue(
        id=row.id,
        name=row.name,
        address=row.address,
        latitude=row.latitude,
        longitude=row.longitude,
    )


def _party_to_domain(row: WatchPartyRow) -> WatchParty:
    return WatchParty(
        id=row.id,
        venue_id=row.venue_id,
        sport=Sport(row.sport),
        title=row.title,
        starts_at=row.starts_at,
        capacity=row.capacity,
        attendees=[a.display_name for a in row.attendees],
    )


class SqlVenueRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, venue: Venue) -> Venue:
        row = VenueRow(
            name=venue.name,
            address=venue.address,
            latitude=venue.latitude,
            longitude=venue.longitude,
        )
        self._session.add(row)
        self._session.commit()
        return _venue_to_domain(row)

    def get(self, venue_id: int) -> Venue | None:
        row = self._session.get(VenueRow, venue_id)
        return None if row is None else _venue_to_domain(row)

    def get_many(self, venue_ids: Iterable[int]) -> dict[int, Venue]:
        rows = self._session.scalars(select(VenueRow).where(VenueRow.id.in_(list(venue_ids))))
        return {row.id: _venue_to_domain(row) for row in rows}


class SqlWatchPartyRepository:
    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, party: WatchParty) -> WatchParty:
        row = WatchPartyRow(
            venue_id=party.venue_id,
            sport=party.sport.value,
            title=party.title,
            starts_at=party.starts_at,
            capacity=party.capacity,
        )
        self._session.add(row)
        self._session.commit()
        return _party_to_domain(row)

    def get(self, party_id: int) -> WatchParty | None:
        row = self._session.get(WatchPartyRow, party_id)
        return None if row is None else _party_to_domain(row)

    def list_upcoming(self, after: datetime, sport: Sport | None = None) -> list[WatchParty]:
        stmt = select(WatchPartyRow).where(WatchPartyRow.starts_at > after)
        if sport is not None:
            stmt = stmt.where(WatchPartyRow.sport == sport.value)
        stmt = stmt.order_by(WatchPartyRow.starts_at)
        return [_party_to_domain(row) for row in self._session.scalars(stmt)]

    def add_attendee(self, party_id: int, display_name: str) -> WatchParty:
        row = self._session.get_one(WatchPartyRow, party_id)
        row.attendees.append(AttendeeRow(display_name=display_name))
        self._session.commit()
        return _party_to_domain(row)
