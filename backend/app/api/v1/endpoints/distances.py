from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.core.database import get_db
from app.models.distance import Distance
from app.models.quartier import Quartier
from app.schemas.distance import DistanceCreate, DistanceResponse
from app.services.geocoding import GeocodingService

router = APIRouter(prefix="/distances", tags=["Distances"])
geocoding = GeocodingService()

@router.post("/", response_model=DistanceResponse, status_code=status.HTTP_201_CREATED)
def create_distance(distance: DistanceCreate, db: Session = Depends(get_db)):
    """Créer une distance manuellement"""
    db_distance = Distance(**distance.model_dump())
    db.add(db_distance)
    db.commit()
    db.refresh(db_distance)
    return db_distance

@router.post("/calculer-toutes")
def calculer_toutes_distances(db: Session = Depends(get_db)):
    """Calcule automatiquement toutes les distances entre quartiers avec geopy"""
    quartiers = db.query(Quartier).all()
    
    if len(quartiers) < 2:
        return {"message": "Il faut au moins 2 quartiers pour calculer les distances"}
    
    count = 0
    for i, q1 in enumerate(quartiers):
        for q2 in quartiers[i+1:]:
            # Utiliser geopy pour calculer la distance exacte
            distance = geocoding.calculer_distance_geodesique(
                q1.latitude, q1.longitude,
                q2.latitude, q2.longitude
            )
            temps = int(distance * 2)  # 2 minutes par km en moyenne
            
            # Vérifier si la distance existe déjà
            existing = db.query(Distance).filter(
                ((Distance.origine_id == q1.id) & (Distance.destination_id == q2.id)) |
                ((Distance.origine_id == q2.id) & (Distance.destination_id == q1.id))
            ).first()
            
            if existing:
                existing.distance_km = round(distance, 2)
                existing.temps_min = temps
            else:
                # Créer les deux sens (aller et retour)
                new_dist1 = Distance(
                    origine_id=q1.id,
                    destination_id=q2.id,
                    distance_km=round(distance, 2),
                    temps_min=temps
                )
                new_dist2 = Distance(
                    origine_id=q2.id,
                    destination_id=q1.id,
                    distance_km=round(distance, 2),
                    temps_min=temps
                )
                db.add(new_dist1)
                db.add(new_dist2)
            count += 1
    
    db.commit()
    return {
        "message": f"{count} distances calculées avec succès (aller-retour)",
        "total_quartiers": len(quartiers),
        "methode": "geopy.geodesic"
    }

@router.post("/geocoder-quartier/{quartier_id}")
def geocoder_quartier(
    quartier_id: int, 
    adresse: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Met à jour les coordonnées d'un quartier par géocodage"""
    quartier = db.query(Quartier).filter(Quartier.id == quartier_id).first()
    if not quartier:
        raise HTTPException(status_code=404, detail="Quartier non trouvé")
    
    if geocoding.mettre_a_jour_coordonnees_quartier(quartier, adresse):
        db.commit()
        return {
            "message": f"Coordonnées mises à jour pour {quartier.nom}",
            "latitude": quartier.latitude,
            "longitude": quartier.longitude
        }
    else:
        raise HTTPException(status_code=400, detail="Impossible de géocoder cette adresse")

@router.post("/geocoder-tous-quartiers")
def geocoder_tous_quartiers(db: Session = Depends(get_db)):
    """Géocode tous les quartiers automatiquement"""
    quartiers = db.query(Quartier).filter(
        (Quartier.latitude == 0) | (Quartier.latitude.is_(None))
    ).all()
    
    results = []
    for quartier in quartiers:
        if geocoding.mettre_a_jour_coordonnees_quartier(quartier):
            results.append({
                "nom": quartier.nom,
                "latitude": quartier.latitude,
                "longitude": quartier.longitude,
                "status": "success"
            })
            db.commit()
        else:
            results.append({
                "nom": quartier.nom,
                "status": "failed"
            })
    
    return {
        "message": f"Traitement terminé",
        "total": len(quartiers),
        "resultats": results
    }

@router.get("/", response_model=List[DistanceResponse])
def get_distances(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """Liste toutes les distances"""
    distances = db.query(Distance).offset(skip).limit(limit).all()
    return distances

@router.get("/{distance_id}", response_model=DistanceResponse)
def get_distance(distance_id: int, db: Session = Depends(get_db)):
    """Récupère une distance par ID"""
    distance = db.query(Distance).filter(Distance.id == distance_id).first()
    if not distance:
        raise HTTPException(status_code=404, detail="Distance non trouvée")
    return distance

@router.get("/entre-quartiers/{q1_id}/{q2_id}")
def get_distance_entre_quartiers(q1_id: int, q2_id: int, db: Session = Depends(get_db)):
    """Récupère la distance entre deux quartiers"""
    distance = db.query(Distance).filter(
        Distance.origine_id == q1_id,
        Distance.destination_id == q2_id
    ).first()
    
    if not distance:
        raise HTTPException(status_code=404, detail="Distance non trouvée entre ces quartiers")
    
    return {
        "origine_id": q1_id,
        "destination_id": q2_id,
        "distance_km": distance.distance_km,
        "temps_min": distance.temps_min
    }

@router.delete("/{distance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_distance(distance_id: int, db: Session = Depends(get_db)):
    """Supprime une distance"""
    distance = db.query(Distance).filter(Distance.id == distance_id).first()
    if not distance:
        raise HTTPException(status_code=404, detail="Distance non trouvée")
    db.delete(distance)
    db.commit()
    return None
