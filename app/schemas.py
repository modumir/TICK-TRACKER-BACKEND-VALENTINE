from pydantic import BaseModel
from datetime import datetime

class Sighting(BaseModel):
    id: str
    date: datetime
    location: str
    species: str
    latinName: str

    class Config:
        from_attributes = True