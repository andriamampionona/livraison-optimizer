from pydantic import BaseModel
from typing import Optional

class VehiculeBase(BaseModel):
    immatriculation: str
    capacite_kg: float
    consommation_l_100km: float  # Changé pour correspondre au modèle

class VehiculeCreate(VehiculeBase):
    pass

class VehiculeUpdate(BaseModel):
    immatriculation: Optional[str] = None
    capacite_kg: Optional[float] = None
    consommation_l_100km: Optional[float] = None  # Changé ici aussi
    disponible: Optional[bool] = None

class VehiculeResponse(VehiculeBase):
    id: int
    disponible: bool
    
    class Config:
        from_attributes = True
