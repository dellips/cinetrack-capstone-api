from pydantic import BaseModel
from datetime import date, time

class ScheduleSchema(BaseModel):
    schedule_id: str
    movie_id: str
    studio_id: str
    show_date: date
    start_time: time
    price: int
    status: str

    model_config = {
        "from_attributes": True
    }