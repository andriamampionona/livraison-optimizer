from pydantic import BaseModel
from datetime import date
from typing import Optional

from app.schemas.client import ClientResponse

class ColisBase(BaseModel):
    reference: str
    poids: float
    volume: Optional[float] = None
    date_livraison: date
    client_id: int

class ColisCreate(ColisBase):
    pass

class ColisUpdate(BaseModel):
    reference: Optional[str] = None
    poids: Optional[float] = None
    volume: Optional[float] = None
    date_livraison: Optional[date] = None
    statut: Optional[str] = None
    client_id: Optional[int] = None

class ColisResponse(ColisBase):
    id: int
    statut: str
    client: Optional[ClientResponse] = None  # Ajouter la relation client
    
    class Config:
        from_attributes = True
