from pydantic import BaseModel
from typing import Optional

from app.schemas.quartier import QuartierResponse

class ClientBase(BaseModel):
    nom: str
    telephone: Optional[str] = None
    adresse: Optional[str] = None
    quartier_id: int

class ClientCreate(ClientBase):
    pass

class ClientUpdate(BaseModel):
    nom: Optional[str] = None
    telephone: Optional[str] = None
    adresse: Optional[str] = None
    quartier_id: Optional[int] = None

class ClientResponse(ClientBase):
    id: int
    quartier: Optional[QuartierResponse] = None  # Ajouter la relation quartier
    
    class Config:
        from_attributes = True
