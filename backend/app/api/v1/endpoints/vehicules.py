from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.models.vehicule import Vehicule
from app.schemas.vehicule import VehiculeCreate, VehiculeUpdate, VehiculeResponse

router = APIRouter(prefix="/vehicules", tags=["Véhicules"])

@router.post("/", response_model=VehiculeResponse, status_code=status.HTTP_201_CREATED)
def create_vehicule(vehicule: VehiculeCreate, db: Session = Depends(get_db)):
    db_vehicule = Vehicule(**vehicule.model_dump())  # Changé dict() à model_dump() pour Pydantic v2
    db.add(db_vehicule)
    db.commit()
    db.refresh(db_vehicule)
    return db_vehicule

@router.get("/", response_model=List[VehiculeResponse])
def get_vehicules(
    skip: int = 0, 
    limit: int = 100, 
    disponible: Optional[bool] = None, 
    db: Session = Depends(get_db)
):
    query = db.query(Vehicule)
    if disponible is not None:
        query = query.filter(Vehicule.disponible == disponible)
    
    vehicules = query.offset(skip).limit(limit).all()
    return vehicules

@router.get("/{vehicule_id}", response_model=VehiculeResponse)
def get_vehicule(vehicule_id: int, db: Session = Depends(get_db)):
    vehicule = db.query(Vehicule).filter(Vehicule.id == vehicule_id).first()
    if not vehicule:
        raise HTTPException(status_code=404, detail="Véhicule non trouvé")
    return vehicule

@router.put("/{vehicule_id}", response_model=VehiculeResponse)
def update_vehicule(
    vehicule_id: int, 
    vehicule_update: VehiculeUpdate, 
    db: Session = Depends(get_db)
):
    vehicule = db.query(Vehicule).filter(Vehicule.id == vehicule_id).first()
    if not vehicule:
        raise HTTPException(status_code=404, detail="Véhicule non trouvé")
    
    for field, value in vehicule_update.model_dump(exclude_unset=True).items():
        setattr(vehicule, field, value)
    
    db.commit()
    db.refresh(vehicule)
    return vehicule

@router.delete("/{vehicule_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_vehicule(vehicule_id: int, db: Session = Depends(get_db)):
    vehicule = db.query(Vehicule).filter(Vehicule.id == vehicule_id).first()
    if not vehicule:
        raise HTTPException(status_code=404, detail="Véhicule non trouvé")
    
    db.delete(vehicule)
    db.commit()
    return None
