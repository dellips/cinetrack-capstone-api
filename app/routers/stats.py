from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import date
from app.database.database import get_db
from app.services.stats_service import get_summary_service, get_trends_service, get_occupancy_service
from app.schemas.stats_schema import SummaryResponse, TrendResponse

router = APIRouter(prefix="/stats", tags=["Stats"])

@router.get("/summary", response_model=SummaryResponse)
def get_summary(
    start_date: str = None,
    end_date: str = None,
    period: str = "daily",
    city: str = None,
    cinema_id: str = None,
    studio_id: str = None,
    compare: bool = True,
    db: Session = Depends(get_db)
):
    return get_summary_service(
        db, start_date, end_date, period, 
        city, cinema_id, studio_id, compare
    )

@router.get("/trends", response_model=list[TrendResponse])
def get_trends(
    start_date: date = None,
    end_date: date = None,
    group_by: str = "hour",
    metric: str = "tickets",
    cinema_id: str = None,
    movie_id: str = None,
    db: Session = Depends(get_db)
):
    return get_trends_service(
        db, start_date, end_date, 
        group_by, metric, cinema_id, movie_id
    )

@router.get("/occupancy-hourly")
def occupancy_hourly(
    selected_date: date = None,
    cinema_id: str = None,
    movie_id: str = None,
    db: Session = Depends(get_db)
):

    return get_occupancy_service(
        db, selected_date, 
        cinema_id, movie_id
    )
