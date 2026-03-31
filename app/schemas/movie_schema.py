from pydantic import BaseModel
from typing import List

class MovieSchema(BaseModel):
    movie_id: str
    title: str
    genre: List[str]
    rating_usia: str
    duration_min: int

    model_config = {
        "from_attributes": True
    }