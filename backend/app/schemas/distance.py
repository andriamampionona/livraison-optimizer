from pydantic import BaseModel
from typing import Optional

class DistanceBase(BaseModel):
    origine_id: int
    destination_id: int
    distance_km: float
    temps_min: int

class DistanceCreate(DistanceBase):
    pass

class DistanceUpdate(BaseModel):
    distance_km: Optional[float] = None
    temps_min: Optional[int] = None

class DistanceResponse(DistanceBase):
    id: int
    
    class Config:
        from_attributes = True
