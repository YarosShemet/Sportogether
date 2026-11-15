"""Business errors. Services raise them; the API layer maps them to HTTP codes."""


class DomainError(Exception):
    pass


class NotFoundError(DomainError):
    def __init__(self, entity: str, entity_id: int) -> None:
        super().__init__(f"{entity} {entity_id} not found")


class WatchPartyFullError(DomainError):
    def __init__(self, party_id: int) -> None:
        super().__init__(f"Watch party {party_id} is full")
