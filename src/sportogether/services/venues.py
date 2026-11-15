from sportogether.domain.errors import NotFoundError
from sportogether.domain.models import Venue
from sportogether.repositories.base import VenueRepository


class VenueService:
    def __init__(self, venues: VenueRepository) -> None:
        self._venues = venues

    def create(self, venue: Venue) -> Venue:
        return self._venues.add(venue)

    def get(self, venue_id: int) -> Venue:
        venue = self._venues.get(venue_id)
        if venue is None:
            raise NotFoundError("Venue", venue_id)
        return venue
