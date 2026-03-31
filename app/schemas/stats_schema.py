from pydantic import BaseModel

class SummaryResponse(BaseModel):
    total_tickets: int
    total_tickets_diff: float | None = None
    revenue: float
    revenue_diff: float | None = None
    avg_occupancy: float
    avg_occupancy_diff: float | None = None
    active_movies: int
    active_cinemas: int
    total_cinemas: int

class TrendResponse(BaseModel):
    date: str | None = None
    hour: str | None = None
    total_tickets: int | None = None
    total_revenue: int | None = None