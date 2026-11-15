from sqlalchemy import Engine, create_engine
from sqlalchemy.pool import StaticPool

IN_MEMORY_SQLITE = ("sqlite://", "sqlite:///:memory:")


def make_engine(database_url: str) -> Engine:
    if not database_url.startswith("sqlite"):
        return create_engine(database_url)
    # FastAPI runs sync endpoints in a thread pool, so SQLite must allow other threads.
    # An in-memory DB lives inside one connection: StaticPool shares that connection.
    return create_engine(
        database_url,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool if database_url in IN_MEMORY_SQLITE else None,
    )
