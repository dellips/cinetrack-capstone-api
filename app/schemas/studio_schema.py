from pydantic import BaseModel

class StudioSchema(BaseModel):
    studio_id: str
    cinema_id: str
    studio_name: str
    total_capacity: int
    screen_type: str

    model_config = {
        "from_attributes": True
    }