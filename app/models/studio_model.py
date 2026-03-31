from sqlalchemy import Column, Integer, String
from app.database.database import Base

class Studio(Base):
    __tablename__ = "Studio"

    studio_id = Column(String, primary_key=True, index=True)
    cinema_id = Column(String)
    studio_name = Column(String)
    total_capacity = Column(Integer)
    screen_type = Column(String)
