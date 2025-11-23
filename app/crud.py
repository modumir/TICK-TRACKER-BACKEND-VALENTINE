from typing import List, Optional
from dateutil.relativedelta import relativedelta
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func
from . import models, schemas

def get_all_sightings(db: Session):
    return db.query(models.Sighting).all()


def get_sighting_by_id(db: Session, sighting_id: str):
    return db.query(models.Sighting).filter(models.Sighting.id == sighting_id).first()


def delete_sighting(db: Session, sighting_id: str):
    row = db.query(models.Sighting.id).filter(models.Sighting.id == sighting_id).first()
    if not row:
        return []

    record = get_sighting_by_id(db, sighting_id)
    if record:
        db.delete(record)
        db.commit()
    return record


def create_sighting(db: Session, sighting: schemas.Sighting) -> models.Sighting:
    db_sighting = models.Sighting(**sighting.dict())
    db.add(db_sighting)
    db.commit()
    db.refresh(db_sighting)
    return db_sighting


def search_sightings(
        db: Session,
        start_date,
        end_date,
        location: Optional[str] = None,
        species: Optional[str] = None
):
    query = db.query(models.Sighting)

    if start_date:
        try:
            start_date = datetime.fromisoformat(start_date).date()
        except Exception:
            return []

        query = query.filter(models.Sighting.date >= start_date)

    if end_date:
        try:
            end_date = datetime.fromisoformat(end_date).date()
        except Exception:
            return []

        query = query.filter(models.Sighting.date <= end_date)

    if location:
        location = location.title()
        if not valid_location(location, db):
            return []
    
        query = query.filter(models.Sighting.location == location)

    if species:
        species = species.title()
        if not valid_species(species, db):
            return []

        query = query.filter(models.Sighting.species == species)
    
    return query.order_by(models.Sighting.date.desc()).all()


def sightings_per_region(db: Session):
    results = (db.query(models.Sighting.location.label("region"),
        func.count(models.Sighting.id).label("count"))
        .group_by(models.Sighting.location)
        .order_by(func.count(models.Sighting.id).desc())
        .all())
    
    return [{"region": row.region, "count": row.count} for row in results]
    
    
def monthly_trend(
        db: Session,
        start_date: str,
        end_date: str,
        location: Optional[str] = None,
        species: Optional[str] = None
):
    if location:
        location = location.title()
        if not valid_location(location, db):
            print("Location not in database")
            return []
    
    if species:
        species = species.title()
        if not valid_species(species, db):
            print("Species not in database")
            return []
           
    try:
        start_date = datetime.fromisoformat(start_date).date()
        end_date = datetime.fromisoformat(end_date).date()
    except Exception:
        return []

    # align to the start of the week 
    start_month = start_date.replace(day=1)
    end_month = end_date.replace(day=1)

    query = db.query(func.date_trunc("month", models.Sighting.date).label("month"),
                 func.count(models.Sighting.id).label("count"))

    query = query.filter(models.Sighting.date >= start_month)
    query = query.filter(models.Sighting.date <= end_month)   

    if location:
        query = query.filter(models.Sighting.location == location)
    if species:
        query = query.filter(models.Sighting.species == species)
    
    results = (query.group_by("month")
        .order_by("month")
        .all())

    counts = {row.month.date(): row.count for row in results}

    monthly_data = []
    current_month = start_month
    while current_month <= end_month:
        monthly_data.append({
        "month": current_month,
        "count": counts.get(current_month, 0)
        })
        current_month += relativedelta(months=1)


    return monthly_data



def weekly_trend(
        db: Session,
        start_date: str,
        end_date: str,
        location: Optional[str] = None,
        species: Optional[str] = None,
):  

    if location:
        location = location.title()
        if not valid_location(location, db):
            print("Location not in database")
            return []
    
    if species:
        species = species.title()
        if not valid_species(species, db):
            print("Species not in database")
            return []
           
    try:
        start_date = datetime.fromisoformat(start_date).date()
        end_date = datetime.fromisoformat(end_date).date()
    except Exception:
        return []

    # align to the start of the week 
    start_week = start_date - timedelta(days=start_date.weekday())
    end_week = end_date - timedelta(days=end_date.weekday())

    # build SQL query
    query = db.query(
        func.date_trunc("week", models.Sighting.date).label("week"),
        func.count(models.Sighting.id).label("count")
    )

    # apply filters
    query = query.filter(models.Sighting.date >= start_week)
    query = query.filter(models.Sighting.date <= end_week)

    if location:
        query = query.filter(models.Sighting.location == location)

    if species:
        query = query.filter(models.Sighting.species == species)

    results = (
        query.group_by("week")
             .order_by("week")
             .all()
    )

    counts = {row.week.date(): row.count for row in results}

    # fill missing weeks
    weekly_data = []
    current_week = start_week

    while current_week <= end_week:
        weekly_data.append({
            "week": current_week,
            "count": counts.get(current_week, 0)
        })
        current_week += timedelta(weeks=1)

    return weekly_data


def unique_locations(db: Session):
    rows = db.query(models.Sighting.location).distinct().all()
    return [row for row in rows]


def unique_species(db: Session):
    rows = db.query(models.Sighting.species).distinct().all()
    return [row for row in rows]

def valid_location(location, db):
    return db.query(models.Sighting).filter(models.Sighting.location == location).first()

def valid_species(species, db):
    return db.query(models.Sighting).filter(models.Sighting.species == species).first()