from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import List

from app.database.database import get_db
from app.services.cinemas_service import get_cinemas, get_cinema_detail
from app.schemas.cinema_schema import CinemaResponse, CinemaDetailResponse

router = APIRouter(prefix="/cinemas", tags=["Cinemas"])

@router.get("/", 
            response_model=List[CinemaResponse],
            summary="Get all cinemas",
            description="Return list of cinemas for map view"
        )
def cinemas(
    city: str = None,
    name: str = None,
    db: Session = Depends(get_db)
):
    return get_cinemas(db, city, name)

@router.get("/{cinema_id}",
            response_model=CinemaResponse,
            summary="Get cinema detail",
            description="Return stats and occupancy for a cinema"
        )
def cinema_detail(
    cinema_id: str,
    db: Session = Depends(get_db)
):
    return get_cinema_detail(db, cinema_id)