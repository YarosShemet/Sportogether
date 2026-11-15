from fastapi import APIRouter

from sportogether.domain.models import Sport

router = APIRouter(prefix="/sports", tags=["sports"])


@router.get("")
def list_sports() -> list[Sport]:
    return list(Sport)
