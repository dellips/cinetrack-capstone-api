from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from typing import List
from datetime import date
from sqlalchemy import func
from app.routers import stats, cinemas

from app.database.database import get_db
from app.schemas.movie_schema import MovieSchema
from app.models.movie_model import Movie
from app.schemas.cinema_schema import CinemaSchema
from app.models.cinema_model import Cinema
from app.schemas.studio_schema import StudioSchema
from app.models.studio_model import Studio
from app.schemas.schedule_schema import ScheduleSchema
from app.models.schedule_model import Schedule
from app.schemas.tiket_schema import TiketSchema
from app.models.tiket_model import Tiket
from app.schemas.topmovie_schema import TopMovieSchema

app = FastAPI()

app.include_router(stats.router)
app.include_router(cinemas.router)

@app.get("/")
def root():
    return {"message": "Cinema Analytics API is running 🏃‍♂️"}

def parse_genre(genre_str: str):
    if not genre_str:
        return []
    return [g.strip() for g in genre_str.split(",")]

@app.get("/movies", response_model=List[MovieSchema])
def get_movies(db: Session = Depends(get_db)):
    movies = db.query(Movie).all()

    return [
        {
            "movie_id": m.movie_id,
            "title": m.title,
            "genre": parse_genre(m.genre),
            "rating_usia": m.rating_usia,
            "duration_min": m.duration_min
        }
        for m in movies
    ]

@app.get("/cinemas", response_model=List[CinemaSchema])
def get_cinemas(db: Session = Depends(get_db)):
    cinemas = db.query(Cinema).all()
    return cinemas

@app.get("/studios", response_model=List[StudioSchema])
def get_studios(db: Session = Depends(get_db)):
    studios = db.query(Studio).all()
    return studios

@app.get("/schedules", response_model=List[ScheduleSchema])
def get_schedules(db: Session = Depends(get_db)):
    schedules = db.query(Schedule).limit(10).all()
    return schedules

@app.get("/tikets", response_model=List[TiketSchema])
def get_tikets(db: Session = Depends(get_db)):
    tikets = db.query(Tiket).limit(10).all()
    return tikets

@app.get("/movie/top5", response_model=List[TopMovieSchema])
def top_5_movies(db: Session = Depends(get_db)):
    today = date.today()

    top_movies = db.query(
        Movie.title,
        func.count(Tiket.tiket_id).label("tickets_sold")
    ).join(Schedule, Schedule.movie_id == Movie.movie_id)\
     .join(Tiket, Tiket.schedule_id == Schedule.schedule_id)\
     .filter(func.date(Tiket.trans_time) == today)\
     .group_by(Movie.title)\
     .order_by(func.count(Tiket.tiket_id).desc())\
     .limit(5)\
     .all()

    result = [{
        "title": title or "Unknown",
        "tickets_sold": int(tickets_sold or 0)
    }
    for title, tickets_sold in top_movies
    ]

    return result

