from sqlalchemy import func
from datetime import datetime, timedelta, date
from app.services.stats_service import get_summary_service, get_occupancy_service, get_trends_service
from app.models.cinema_model import Cinema
from app.models.schedule_model import Schedule
from app.models.studio_model import Studio

def get_cinemas(db, cinema_id):
    query = db.query(Cinema).filter(Cinema.cinema_id == cinema_id).first()

    if not query:
        return None
    
    summary = get_summary_service(
        db,
        start_date=None,
        end_date=None,
        period="daily",
        city=None,
        cinema_id=cinema_id,
        studio_id=None,
        compare=False
    )

    occupancy = get_occupancy_service(
        db,
        date=datetime.today().date(),
        cinema_id=cinema_id
    )
    
    return {
        "cinema_id": query.cinema_id,
        "name": query.cinema_name,
        "city": query.city,
        "is_active": query.is_active,
        "stats": summary,
        "occupancy_today": occupancy
    }

def get_cinema_detail(db, cinema_id):
    query = db.query(Cinema).filter(Cinema.cinema_id == cinema_id).first()

    if not query:
        return None
    
    today = date.today()

    is_active = db.query(Schedule).join(Studio)\
        .filter(Studio.cinema_id == cinema_id,
        func.date(Schedule.show_date) == today
        ).first() is not None

    stats = get_summary_service(
        db=db,
        start_date=None,
        end_date=None,
        period="daily",
        city=None,
        cinema_id=cinema_id,
        studio_id=None,
        compare=False
    )

    occupancy_today = get_occupancy_service(
        db=db,
        date=today,
        cinema_id=cinema_id
    )

    trends = get_trends_service(
        db=db,
        start_date=today - timedelta(days=6),
        end_date=today,
        group_by="day",
        metric="tickets",
        cinema_id=cinema_id
    )

    return {
        "cinema_id": query.cinema_id,
        "name": query.cinema_name,
        "city": query.city,
        "is_active": is_active,

        "stats": stats,
        "occupancy_today": occupancy_today,
        "trends": trends
    }