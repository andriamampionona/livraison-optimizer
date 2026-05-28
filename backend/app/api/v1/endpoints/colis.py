from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session, joinedload
from typing import List, Optional
from datetime import date

from app.core.database import get_db
from app.models.colis import Colis
from app.schemas.colis import ColisCreate, ColisUpdate, ColisResponse

router = APIRouter(prefix="/colis", tags=["Colis"])

@router.post("/", response_model=ColisResponse, status_code=status.HTTP_201_CREATED)
def create_colis(colis: ColisCreate, db: Session = Depends(get_db)):
    db_colis = Colis(**colis.model_dump())
    db.add(db_colis)
    db.commit()
    db.refresh(db_colis)
    return db_colis

@router.get("/", response_model=List[ColisResponse])
def get_colis(
    skip: int = 0,
    limit: int = 100,
    date_livraison: Optional[date] = None,
    statut: Optional[str] = None,
    db: Session = Depends(get_db)
):
    # Utiliser joinedload pour charger la relation client
    query = db.query(Colis).options(joinedload(Colis.client))
    
    if date_livraison:
        query = query.filter(Colis.date_livraison == date_livraison)
    if statut:
        query = query.filter(Colis.statut == statut)
    
    colis = query.offset(skip).limit(limit).all()
    return colis

@router.get("/{colis_id}", response_model=ColisResponse)
def get_colis(colis_id: int, db: Session = Depends(get_db)):
    # Charger la relation client
    colis = db.query(Colis).options(joinedload(Colis.client)).filter(Colis.id == colis_id).first()
    if not colis:
        raise HTTPException(status_code=404, detail="Colis non trouvé")
    return colis

@router.put("/{colis_id}", response_model=ColisResponse)
def update_colis(colis_id: int, colis_update: ColisUpdate, db: Session = Depends(get_db)):
    colis = db.query(Colis).filter(Colis.id == colis_id).first()
    if not colis:
        raise HTTPException(status_code=404, detail="Colis non trouvé")
    
    for field, value in colis_update.model_dump(exclude_unset=True).items():
        setattr(colis, field, value)
    
    db.commit()
    db.refresh(colis)
    return colis

@router.delete("/{colis_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_colis(colis_id: int, db: Session = Depends(get_db)):
    colis = db.query(Colis).filter(Colis.id == colis_id).first()
    if not colis:
        raise HTTPException(status_code=404, detail="Colis non trouvé")
    
    db.delete(colis)
    db.commit()
    return None
