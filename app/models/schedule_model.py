from sqlalchemy import Column, Integer, String, Date, Time
from app.database.database import Base

class Schedule(Base):
    __tablename__ = "Schedules"

    schedule_id = Column(String, primary_key=True, index=True)
    movie_id = Column(String)
    studio_id = Column(String)
    show_date = Column(Date)
    start_time = Column(Time)
    price = Column(Integer)
    status = Column(String)