from pydantic import BaseModel

class CinemaSchema(BaseModel):
    cinema_id: str
    cinema_name: str
    city: str
    address: str

    model_config = {
        "from_attributes": True
    }

class CinemaResponse(BaseModel):
    cinema_id: str
    cinema_name: str
    city: str
    latitude: float
    longitude: float
    is_active: bool

class CinemaDetailResponse(BaseModel):
    cinema_id: str
    cinema_name: str
    city: str
    is_active: bool
    stats: dict
    occupancy_today: list