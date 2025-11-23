from sqlalchemy import Column, Integer, String, DateTime
from .database import Base

class Sighting(Base):
    __tablename__ = "tick_sightings"

    id = Column(String, primary_key=True, index=True)
    date = Column(DateTime)
    location = Column(String)
    species = Column(String)
    latinName = Column(String)