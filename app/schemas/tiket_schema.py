from pydantic import BaseModel
from datetime import datetime

class TiketSchema(BaseModel):
    tiket_id: str
    schedule_id: str
    seat_category: str
    final_price: float
    trans_time: datetime
    payment_type: str

    model_config = {
        "from_attributes": True
    }