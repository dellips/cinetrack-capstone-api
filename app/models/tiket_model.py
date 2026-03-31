from sqlalchemy import Column, String, DateTime, Float
from sqlalchemy.sql import func
from app.database.database import Base

class Tiket(Base):
    __tablename__ = "Tiket"

    tiket_id = Column(String, primary_key=True, index=True)
    schedule_id = Column(String)
    seat_category = Column(String)
    final_price = Column(Float)
    trans_time = Column(DateTime(timezone=True), server_default=func.now())
    payment_type = Column(String)
