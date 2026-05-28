from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import date
from typing import Optional

from app.core.database import get_db
from app.services.optimisation import OptimisationLivraison
from app.schemas.optimisation import TourneeResponse, PlanificationResponse, EtapeTournee, TourneeRequest

router = APIRouter(prefix="/optimisation", tags=["Optimisation"])

@router.post("/tournee", response_model=TourneeResponse)
def optimiser_tournee(
    request: TourneeRequest,
    db: Session = Depends(get_db)
):
    """Optimise une tournée de livraison"""
    if not request.date_livraison:
        request.date_livraison = date.today()
    
    optim = OptimisationLivraison(db)
    optim.charger_quartiers()
    
    # Récupérer les livraisons
    livraisons = optim.get_livraisons_par_quartier(request.date_livraison)
    
    if not livraisons:
        raise HTTPException(
            status_code=404,
            detail=f"Aucune livraison trouvée pour le {request.date_livraison}"
        )
    
    quartiers_indices = [optim.quartier_to_idx[qid] for qid in livraisons.keys() if qid in optim.quartier_to_idx]
    
    if not quartiers_indices:
        raise HTTPException(status_code=404, detail="Aucun quartier valide trouvé")
    
    # Générer et optimiser la tournée
    tournee = optim.generer_tournee_gloutonne_avec_depot(quartiers_indices)
    
    if request.methode == "2opt":
        tournee = optim.optimiser_2opt_avec_depot(tournee)
    
    # Calculer les détails
    distance_totale = optim.calculer_distance_totale(tournee)
    details = optim.get_details_tournee(tournee)
    temps_total = optim.calculer_temps_total(tournee)
    
    return TourneeResponse(
        date_livraison=request.date_livraison,
        tournee=[optim.quartiers[idx].id for idx in tournee],
        tournee_details=[EtapeTournee(**d) for d in details],
        distance_totale_km=round(distance_totale, 2),
        nb_etapes=len(tournee),
        methode_optimisation=request.methode,
        duree_estimee_min=temps_total
    )

@router.post("/planification", response_model=PlanificationResponse)
def planifier_livraisons(
    date_livraison: Optional[date] = Query(None, description="Date de livraison"),
    db: Session = Depends(get_db)
):
    """Planification complète avec répartition par véhicules"""
    if not date_livraison:
        date_livraison = date.today()
    
    optim = OptimisationLivraison(db)
    resultat = optim.planifier_tournees(date_livraison)
    
    if "error" in resultat:
        raise HTTPException(status_code=400, detail=resultat["error"])
    
    return PlanificationResponse(**resultat)

@router.get("/statistiques/{date_livraison}")
def get_statistiques_livraison(
    date_livraison: date,
    db: Session = Depends(get_db)
):
    """Retourne les statistiques pour une date donnée"""
    from app.models.colis import Colis
    from app.models.client import Client
    
    total_colis = db.query(Colis).filter(Colis.date_livraison == date_livraison).count()
    total_clients = db.query(Client).join(Colis).filter(Colis.date_livraison == date_livraison).distinct().count()
    
    poids_total = db.query(Colis).filter(Colis.date_livraison == date_livraison).with_entities(
        db.func.sum(Colis.poids)
    ).scalar() or 0
    
    return {
        "date_livraison": date_livraison,
        "total_colis": total_colis,
        "total_clients": total_clients,
        "poids_total_kg": round(poids_total, 2)
    }
