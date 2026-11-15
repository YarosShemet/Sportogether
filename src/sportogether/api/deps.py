"""Dependency wiring: the only place that knows which concrete repos are used.

Tests swap any of these with `app.dependency_overrides[get_x] = ...`.
"""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.orm import Session

from sportogether.repositories.sql import SqlVenueRepository, SqlWatchPartyRepository
from sportogether.services.venues import VenueService
from sportogether.services.watch_parties import WatchPartyService


def get_session(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session


SessionDep = Annotated[Session, Depends(get_session)]


def get_venue_service(session: SessionDep) -> VenueService:
    return VenueService(SqlVenueRepository(session))


def get_watch_party_service(session: SessionDep) -> WatchPartyService:
    return WatchPartyService(SqlWatchPartyRepository(session), SqlVenueRepository(session))


VenueServiceDep = Annotated[VenueService, Depends(get_venue_service)]
WatchPartyServiceDep = Annotated[WatchPartyService, Depends(get_watch_party_service)]
