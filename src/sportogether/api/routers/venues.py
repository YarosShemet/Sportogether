from fastapi import APIRouter, status

from sportogether.api.deps import VenueServiceDep
from sportogether.api.schemas import VenueIn, VenueOut

router = APIRouter(prefix="/venues", tags=["venues"])


@router.post("", status_code=status.HTTP_201_CREATED)
def create_venue(body: VenueIn, service: VenueServiceDep) -> VenueOut:
    return VenueOut.model_validate(service.create(body.to_domain()))


@router.get("/{venue_id}")
def get_venue(venue_id: int, service: VenueServiceDep) -> VenueOut:
    return VenueOut.model_validate(service.get(venue_id))
