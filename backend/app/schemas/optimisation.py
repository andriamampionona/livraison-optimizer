from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class TourneeRequest(BaseModel):
    date_livraison: Optional[date] = None
    methode: str = "2opt"
    vehicule_id: Optional[int] = None

class EtapeTournee(BaseModel):
    quartier_id: int
    quartier_nom: str
    ordre: int
    distance_km: float
    cumul_km: float

class TourneeResponse(BaseModel):
    date_livraison: date
    tournee: List[int]
    tournee_details: List[EtapeTournee]
    distance_totale_km: float
    nb_etapes: int
    methode_optimisation: str
    duree_estimee_min: int

class TourneeVehicule(BaseModel):
    vehicule_id: int
    immatriculation: str
    capacite_kg: float
    tournee: List[int]
    tournee_noms: List[str]
    poids_total: float
    distance_km: float
    consommation_l: float
    temps_min: int

class PlanificationResponse(BaseModel):
    date_livraison: date
    total_colis: int
    total_clients: int
    total_quartiers: int
    distance_totale_km: float
    tournees: List[TourneeVehicule]
    carburant_total_l: float
    temps_total_min: int