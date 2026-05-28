from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.models.quartier import Quartier
from app.schemas.quartier import QuartierCreate, QuartierUpdate, QuartierResponse

router = APIRouter(prefix="/quartiers", tags=["Quartiers"])

@router.post("/", response_model=QuartierResponse, status_code=status.HTTP_201_CREATED)
def create_quartier(quartier: QuartierCreate, db: Session = Depends(get_db)):
    db_quartier = Quartier(**quartier.dict())
    db.add(db_quartier)
    db.commit()
    db.refresh(db_quartier)
    return db_quartier

@router.get("/", response_model=List[QuartierResponse])
def get_quartiers(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    quartiers = db.query(Quartier).offset(skip).limit(limit).all()
    return quartiers

@router.get("/{quartier_id}", response_model=QuartierResponse)
def get_quartier(quartier_id: int, db: Session = Depends(get_db)):
    quartier = db.query(Quartier).filter(Quartier.id == quartier_id).first()
    if not quartier:
        raise HTTPException(status_code=404, detail="Quartier non trouvé")
    return quartier

@router.put("/{quartier_id}", response_model=QuartierResponse)
def update_quartier(quartier_id: int, quartier_update: QuartierUpdate, db: Session = Depends(get_db)):
    quartier = db.query(Quartier).filter(Quartier.id == quartier_id).first()
    if not quartier:
        raise HTTPException(status_code=404, detail="Quartier non trouvé")
    
    for field, value in quartier_update.dict(exclude_unset=True).items():
        setattr(quartier, field, value)
    
    db.commit()
    db.refresh(quartier)
    return quartier

@router.delete("/{quartier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_quartier(quartier_id: int, db: Session = Depends(get_db)):
    quartier = db.query(Quartier).filter(Quartier.id == quartier_id).first()
    if not quartier:
        raise HTTPException(status_code=404, detail="Quartier non trouvé")
    
    db.delete(quartier)
    db.commit()
    return None