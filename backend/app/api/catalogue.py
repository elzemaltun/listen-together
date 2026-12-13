from fastapi import APIRouter

from app.models import Track
from app.storage.catalogue import get_tracks

router = APIRouter(prefix="/catalogue", tags=["catalogue"])

@router.get("")
def list_catalogue() -> list[Track]:
    return get_tracks()