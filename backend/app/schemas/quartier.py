from pydantic import BaseModel
from typing import Optional

class QuartierBase(BaseModel):
    nom: str
    latitude: float
    longitude: float
    code_postal: Optional[str] = None

class QuartierCreate(QuartierBase):
    pass

class QuartierUpdate(BaseModel):
    nom: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    code_postal: Optional[str] = None

class QuartierResponse(QuartierBase):
    id: int
    
    class Config:
        from_attributes = True
