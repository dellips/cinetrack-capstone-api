from sqlalchemy import Column, Integer, String
from app.database.database import Base

class Movie(Base):
    __tablename__ = "Movies"

    movie_id = Column(String, primary_key=True, index=True)
    title = Column(String, index=True)
    genre = Column(String)
    rating_usia = Column(String)
    duration_min = Column(Integer)

    @property
    def genre_list(self):
        if not self.genre:
            return []
        return [g.strip() for g in self.genre.split(",")]