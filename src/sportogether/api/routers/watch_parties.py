from typing import Annotated

from fastapi import APIRouter, Query, status

from sportogether.api.deps import WatchPartyServiceDep
from sportogether.api.schemas import JoinIn, NearbyWatchPartyOut, WatchPartyIn, WatchPartyOut
from sportogether.domain.geo import GeoPoint
from sportogether.domain.models import Sport

router = APIRouter(prefix="/watch-parties", tags=["watch parties"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_watch_party(body: WatchPartyIn, service: WatchPartyServiceDep) -> WatchPartyOut:
    return WatchPartyOut.model_validate(service.create(body.to_domain()))


@router.get("")
def search_watch_parties(
    service: WatchPartyServiceDep,
    lat: Annotated[float, Query(ge=-90, le=90)],
    lon: Annotated[float, Query(ge=-180, le=180)],
    radius_km: Annotated[float, Query(gt=0, le=100)] = 10,
    sport: Sport | None = None,
) -> list[NearbyWatchPartyOut]:
    results = service.search_nearby(GeoPoint(lat, lon), radius_km, sport)
    return [NearbyWatchPartyOut.from_result(r) for r in results]


@router.post("/{party_id}/join")
def join_watch_party(party_id: int, body: JoinIn, service: WatchPartyServiceDep) -> WatchPartyOut:
    return WatchPartyOut.model_validate(service.join(party_id, body.display_name))
