from pydantic import BaseModel

class TopMovieSchema(BaseModel):
    title: str
    tickets_sold: int