from sqlalchemy import Column, String
from app.database.database import Base

class Cinema(Base):
    __tablename__ = "Cinema"

    cinema_id = Column(String, primary_key=True, index=True)
    cinema_name = Column(String)
    city = Column(String)
    address = Column(String)

