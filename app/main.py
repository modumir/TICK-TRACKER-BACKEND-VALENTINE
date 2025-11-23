from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import sessionLocal, engine
from . import models, crud, schemas
from typing import Optional
# create tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "Tick Tracker API is running!"}


@app.get("/sightings")
def read_sightings(db: Session = Depends(get_db)):
    return crud.get_all_sightings(db)

@app.get("/sightings/{sighting_id}", response_model=schemas.Sighting)
def get_sighting(sighting_id: str, db: Session = Depends(get_db)):
    sighting = crud.get_sighting_by_id(db, sighting_id)
    if not sighting:
        raise HTTPException(404, detail="Sighting not found")
    return sighting


@app.get("/search", response_model=list[schemas.Sighting])
def search_sightings(
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    location: Optional[str] = None,
    species: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.search_sightings(
        db,
        start_date=start_date,
        end_date=end_date,
        location=location,
        species=species
    )


@app.get("/reports/regions")
def sightings_per_region(db: Session = Depends(get_db)):
    return crud.sightings_per_region(db)

@app.get("/reports/monthly")
def monthly_trend(
    start_date: str,
    end_date: str,
    location: Optional[str] = None,
    species: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.monthly_trend(db, start_date=start_date, end_date=end_date, location=location, species=species)

@app.get("/reports/weekly")
def weekly_trend(
    start_date: str,
    end_date: str,
    location: Optional[str] = None,
    species: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.weekly_trend(db, start_date=start_date, end_date=end_date, location=location, species=species)

@app.get("/locations")
def locations(db: Session = Depends(get_db)):
    return[row[0] for row in crud.unique_locations(db)]

@app.get("/species")
def species(db: Session = Depends(get_db)):
    return[row[0] for row in crud.unique_species(db)]

@app.get("/delete")
def delete(sighting_id: str, db: Session = Depends(get_db)):
    record = crud.delete_sighting(db, sighting_id)
    if not record:
        raise HTTPException(404, "Sighting not found")
    return {"deleted": record}