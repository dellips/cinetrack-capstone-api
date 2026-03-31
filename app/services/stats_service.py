from sqlalchemy import func, cast, Time, Date
from datetime import datetime, timedelta

from app.models.schedule_model import Schedule
from app.models.cinema_model import Cinema
from app.models.studio_model import Studio
from app.models.tiket_model import Tiket

# join table untuk ticket
def base_ticket_query(db, start, end, city, cinema_id, studio_id):
    query = db.query(Tiket)\
        .join(Schedule, Tiket.schedule_id == Schedule.schedule_id)\
        .join(Studio, Schedule.studio_id == Studio.studio_id)\
        .join(Cinema, Studio.cinema_id == Cinema.cinema_id)\
        .filter(func.date(Tiket.trans_time) >= start)\
        .filter(func.date(Tiket.trans_time) <= end)
    
    if city:
        query = query.filter(Cinema.city == city)
    if cinema_id:
        query = query.filter(Studio.cinema_id == cinema_id)
    if studio_id:
        query = query.filter(Schedule.studio_id == studio_id)

    return query

# join table untuk capacitynya
def base_capacity_query(db, start, end, city, cinema_id, studio_id):
    capacity_query = db.query(
        func.sum(Studio.total_capacity)
    )\
    .select_from(Schedule)\
    .join(Studio, Schedule.studio_id == Studio.studio_id)\
    .join(Cinema, Studio.cinema_id == Cinema.cinema_id)\
    .filter(func.date(Schedule.show_date) >= start)\
    .filter(func.date(Schedule.show_date) <= end)

    if city:
        capacity_query = capacity_query.filter(Cinema.city == city)
    if cinema_id:
        capacity_query = capacity_query.filter(Studio.cinema_id == cinema_id)
    if studio_id:
        capacity_query = capacity_query.filter(Schedule.studio_id == studio_id)

    return capacity_query

# perhitungan perbandingan
def calc_growth(current, previous):
    if not previous:
        return 0
    return round(((current - previous) / previous) * 100, 2)

def parse_date(date_val):
    if isinstance(date_val, str):
        return datetime.fromisoformat(date_val).date()
    return date_val

# data summarynya
def get_summary_service(
        db,
        start_date,
        end_date,
        period,
        city,
        cinema_id,
        studio_id,
        compare
):
    today = datetime.today().date()

    # parsing date
    start_date = parse_date(start_date)
    end_date = parse_date(end_date)

    if start_date or end_date:
        start = start_date or today
        end = end_date or today
    else:
        if period == "weekly":
            start = today - timedelta(days=6)
        elif period == "monthly":
            start = today.replace(day=1)
        else:
            start = today
        end = today

    if start > end:
        raise ValueError("Invalid date range.")

    query = base_ticket_query(db, start, end, city, cinema_id, studio_id)

    total_tickets = query.count()
    revenue = query.with_entities(func.sum(Tiket.final_price)).scalar() or 0

    capacity_query = base_capacity_query(db, start, end, city, cinema_id, studio_id)
    total_capacity = capacity_query.scalar() or 1

    avg_occupancy = round((total_tickets / total_capacity) * 100, 2)

    active_movies = query.with_entities(Schedule.movie_id).distinct().count()
    active_cinemas = query.with_entities(Cinema.cinema_id).distinct().count()
    total_cinemas = db.query(Cinema).count()

    result = {
        "total_tickets": total_tickets,
        "revenue": revenue,
        "avg_occupancy": avg_occupancy,
        "active_movies": active_movies,
        "active_cinemas": active_cinemas,
        "total_cinemas": total_cinemas
    }

    if compare:
        delta = (end - start) + timedelta(days=1)
        prev_start = start - delta
        prev_end = end - delta
        
        prev_query = base_ticket_query(db, prev_start, prev_end, city, cinema_id, studio_id)

        prev_total_tickets = prev_query.count()
        prev_revenue = prev_query.with_entities(func.sum(Tiket.final_price)).scalar() or 0

        prev_capacity_query = base_capacity_query(db, prev_start, prev_end, city, cinema_id, studio_id)
        prev_total_capacity = prev_capacity_query.scalar() or 1

        prev_avg_occupancy = round((prev_total_tickets / prev_total_capacity) * 100, 2)

        result.update({
            "total_tickets_diff": calc_growth(total_tickets, prev_total_tickets),
            "total_tickets_previous": prev_total_tickets,
            "revenue_diff": calc_growth(revenue, prev_revenue),
            "revenue_previous": prev_revenue,
            "avg_occupancy_diff": calc_growth(avg_occupancy, prev_avg_occupancy),
            "avg_occupancy_previous": prev_avg_occupancy
        })

    return result

def generate_date_range(start, end):
    dates = []
    current = start
    while current <= end:
        dates.append(current.strftime("%Y-%m-%d"))
        current += timedelta(days=1)
    return dates

def get_trends_service(
        db,
        start_date,
        end_date,
        group_by="hour",
        metric="tickets",
        cinema_id=None,
        movie_id=None
):
    start_date = parse_date(start_date)
    end_date = parse_date(end_date)
    
    today = datetime.today().date()

    start_date = start_date or today
    end_date = end_date or today

    if start_date > end_date:
        raise ValueError("Invalid date range")

    if group_by == "hour":
        key_column = func.extract('hour', Tiket.trans_time)
    elif group_by == "day":
        key_column = func.date(Tiket.trans_time)
    else:
        raise ValueError("Invalid Group By")
    
    if metric == "tickets":
        value_col = func.count(Tiket.tiket_id)
        value_label = "total_tickets"
    elif metric == "revenue":
        value_col = func.coalesce(func.sum(Tiket.final_price), 0)
        value_label = "total_revenue"
    else:
        raise ValueError("Invalid Metric")

    query = db.query(
        key_column.label("key"),
        value_col.label("value")
    )

    query = query.filter(
        func.date(Tiket.trans_time) >= start_date,
        func.date(Tiket.trans_time) <= end_date
    )

    if cinema_id is not None or movie_id is not None:
        query = query.join(Schedule, Tiket.schedule_id == Schedule.schedule_id)\
                     .join(Studio, Schedule.studio_id == Studio.studio_id)

    if cinema_id is not None:
        query = query.filter(Studio.cinema_id == cinema_id)

    if movie_id is not None:
        query = query.filter(Schedule.movie_id == movie_id)

    query = query.group_by("key").order_by("key")

    results = query.all()

    if group_by == "hour":
        data_map = {int(r.key): r.value for r in results}

        return [
            {
                "hour": f"{h:02d}:00",
                value_label: data_map.get(h, 0)
            }
            for h in range(24)
        ]

    elif group_by == "day":
        data_map = {str(r.key): r.value for r in results}

        full_dates = generate_date_range(start_date, end_date)

        return [
            {
                "date": d, 
                value_label: data_map.get(d, 0)
            }
            for d in full_dates
        ]
    
def get_occupancy_service(
        db,
        date,
        cinema_id=None,
        movie_id=None
):
    hour_col = func.extract('hour', cast(Schedule.start_time, Time))

    ticket_query = db.query(
        hour_col.label("hour"),
        func.count(Tiket.tiket_id).label("total_tickets")
    )\
    .join(Schedule, Tiket.schedule_id == Schedule.schedule_id)\
    .join(Studio, Schedule.studio_id == Studio.studio_id)\
    .filter(cast(Schedule.show_date, Date) == date)
    
    if cinema_id is not None:
        ticket_query = ticket_query.filter(Studio.cinema_id == cinema_id)

    if movie_id is not None:
        ticket_query = ticket_query.filter(Schedule.movie_id == movie_id)

    ticket_query = ticket_query.group_by("hour")
    ticket_results = ticket_query.all()
    ticket_map = {int(r.hour): r.total_tickets for r in ticket_results}

    capacity_query = db.query(
        hour_col.label("hour"),
        func.sum(Studio.total_capacity).label("total_capacity")
    )\
    .select_from(Schedule)\
    .join(Studio, Schedule.studio_id == Studio.studio_id)\
    .filter(func.date(Schedule.show_date) == date)

    if cinema_id is not None:
        capacity_query = capacity_query.filter(Studio.cinema_id == cinema_id)

    if movie_id is not None:
        capacity_query = capacity_query.filter(Schedule.movie_id == movie_id)

    capacity_query = capacity_query.group_by("hour")
    capacity_results = capacity_query.all()
    capacity_map = {int(r.hour): r.total_capacity for r in capacity_results}

    result = []

    for h in range(24):
        tickets = ticket_map.get(h, 0)
        capacity = capacity_map.get(h, 0)

        if capacity > 0:
            occupancy = round((tickets / capacity) * 100, 2)
        else:
            occupancy = 0

        result.append({
            "hour": f"{h:02d}:00",
            "tickets": tickets,
            "capacity": capacity,
            "occupancy": occupancy
        })

    return result
