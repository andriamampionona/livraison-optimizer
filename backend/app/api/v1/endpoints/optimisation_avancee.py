from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Dict, Optional
from datetime import date
from collections import defaultdict

from app.core.database import get_db
from app.models.quartier import Quartier
from app.models.client import Client
from app.models.colis import Colis
from app.models.vehicule import Vehicule
from app.models.distance import Distance

router = APIRouter(prefix="/optimisation-avancee", tags=["Optimisation Avancée"])

class OptimisationAvancee:
    def __init__(self, db: Session):
        self.db = db
        self.matrice_distances = {}
        self.quartiers = {}
        self.depot_id = None
        
    def trouver_depot(self):
        """Trouve le quartier du dépôt principal"""
        depot = self.db.query(Quartier).filter(Quartier.nom == "Dépôt Principal").first()
        if not depot:
            depot = self.db.query(Quartier).filter(Quartier.nom.ilike("%dépôt%")).first()
        if depot:
            self.depot_id = depot.id
        return self.depot_id
        
    def charger_donnees(self):
        """Charge les données nécessaires"""
        quartiers = self.db.query(Quartier).all()
        self.quartiers = {q.id: q for q in quartiers}
        
        distances = self.db.query(Distance).all()
        for d in distances:
            self.matrice_distances[(d.origine_id, d.destination_id)] = d.distance_km
            self.matrice_distances[(d.destination_id, d.origine_id)] = d.distance_km
    
    def get_distance(self, origine_id: int, destination_id: int) -> float:
        """Récupère la distance entre deux quartiers"""
        return self.matrice_distances.get((origine_id, destination_id), 0.0)
    
    def trouver_meilleur_vehicule(self, poids_total: float) -> Optional[Vehicule]:
        """Trouve le véhicule le plus adapté"""
        vehicules = self.db.query(Vehicule).filter(
            Vehicule.disponible == True,
            Vehicule.capacite_kg >= poids_total
        ).order_by(Vehicule.consommation_l_100km.asc()).all()
        
        return vehicules[0] if vehicules else None
    
    def optimiser_tournee_2opt_avec_depot(self, quartier_ids: List[int]) -> List[int]:
        """Optimise la tournée en partant et revenant au dépôt"""
        if not quartier_ids:
            return []
        
        if len(quartier_ids) <= 2:
            return [self.depot_id] + quartier_ids + [self.depot_id] if self.depot_id else quartier_ids
        
        def distance_totale(tour):
            dist = 0
            for i in range(len(tour) - 1):
                dist += self.get_distance(tour[i], tour[i+1])
            return dist
        
        # Optimiser l'ordre des quartiers (sans le dépôt)
        meilleure = quartier_ids.copy()
        meilleure_distance = distance_totale(meilleure)
        amelioree = True
        
        while amelioree:
            amelioree = False
            for i in range(1, len(meilleure) - 2):
                for j in range(i + 1, len(meilleure) - 1):
                    nouvelle = meilleure.copy()
                    nouvelle[i:j+1] = reversed(meilleure[i:j+1])
                    nouvelle_distance = distance_totale(nouvelle)
                    
                    if nouvelle_distance < meilleure_distance - 0.001:
                        meilleure = nouvelle
                        meilleure_distance = nouvelle_distance
                        amelioree = True
                        break
                if amelioree:
                    break
        
        # Ajouter le dépôt au début et à la fin
        if self.depot_id:
            return [self.depot_id] + meilleure + [self.depot_id]
        return meilleure
    
    def planifier_tournee_complete(self, date_livraison: date) -> Dict:
        """Planifie la tournée complète avec le meilleur véhicule et colis ordonnés"""
        
        # Trouver le dépôt
        self.trouver_depot()
        
        # 1. Récupérer tous les colis pour la date
        colis = self.db.query(Colis).filter(
            Colis.date_livraison == date_livraison,
            Colis.statut == "en_attente"
        ).all()
        
        if not colis:
            return {"error": f"Aucun colis à livrer le {date_livraison}"}
        
        # 2. Regrouper par quartier
        colis_par_quartier = defaultdict(list)
        for c in colis:
            if c.client and c.client.quartier_id:
                colis_par_quartier[c.client.quartier_id].append(c)
        
        # 3. Calculer les poids par quartier
        poids_par_quartier = {}
        for quartier_id, colis_list in colis_par_quartier.items():
            poids_par_quartier[quartier_id] = sum(c.poids for c in colis_list)
        
        # 4. Trouver le meilleur véhicule
        poids_total = sum(poids_par_quartier.values())
        vehicule = self.trouver_meilleur_vehicule(poids_total)
        
        if not vehicule:
            return {"error": f"Aucun véhicule disponible avec une capacité suffisante ({poids_total} kg)"}
        
        # 5. Charger les distances
        self.charger_donnees()
        
        # 6. Optimiser la tournée (avec départ du dépôt)
        quartiers_a_visiter = list(poids_par_quartier.keys())
        tournee_optimisee = self.optimiser_tournee_2opt_avec_depot(quartiers_a_visiter)
        
        # 7. Construire les détails de la tournée
        details_tournee = []
        distance_totale = 0
        temps_total = 0
        cumul_distance = 0
        
        for i, quartier_id in enumerate(tournee_optimisee):
            quartier = self.quartiers.get(quartier_id)
            if not quartier:
                continue
            
            distance_etape = 0
            temps_etape = 0
            if i > 0:
                distance_etape = self.get_distance(tournee_optimisee[i-1], quartier_id)
                distance_totale += distance_etape
                cumul_distance += distance_etape
                temps_etape = int(distance_etape * 2)
                temps_total += temps_etape
            
            colis_quartier = colis_par_quartier.get(quartier_id, [])
            
            # Marquer le dépôt
            nom_quartier = quartier.nom
            if quartier_id == self.depot_id:
                nom_quartier = "🏠 Dépôt Principal (Départ/Arrivée)"
            
            details_tournee.append({
                "ordre": i + 1,
                "quartier_id": quartier_id,
                "quartier_nom": nom_quartier,
                "distance_etape_km": round(distance_etape, 2),
                "cumul_distance_km": round(cumul_distance, 2),
                "temps_etape_min": temps_etape,
                "cumul_temps_min": temps_total,
                "poids_quartier_kg": round(poids_par_quartier.get(quartier_id, 0), 2),
                "nombre_colis": len(colis_quartier),
                "colis": [
                    {
                        "id": c.id,
                        "reference": c.reference,
                        "poids_kg": c.poids,
                        "client": c.client.nom if c.client else "Inconnu"
                    }
                    for c in colis_quartier
                ]
            })
        
        consommation_totale = (distance_totale * vehicule.consommation_l_100km) / 100
        
        return {
            "date_livraison": str(date_livraison),
            "depart": self.depot_id,
            "resume": {
                "total_colis": len(colis),
                "total_quartiers": len(quartiers_a_visiter),
                "poids_total_kg": round(poids_total, 2),
                "distance_totale_km": round(distance_totale, 2),
                "temps_total_min": temps_total,
                "temps_total_heure": f"{temps_total // 60}h {temps_total % 60}min"
            },
            "vehicule": {
                "id": vehicule.id,
                "immatriculation": vehicule.immatriculation,
                "capacite_kg": vehicule.capacite_kg,
                "consommation_l_100km": vehicule.consommation_l_100km,
                "utilisation_capacite": f"{(poids_total / vehicule.capacite_kg * 100):.1f}%",
                "carburant_estime_l": round(consommation_totale, 2)
            },
            "tournee": details_tournee,
            "statistiques": {
                "distance_moyenne_par_etape": round(distance_totale / max(len(details_tournee) - 2, 1), 2),
                "poids_moyen_par_etape": round(poids_total / max(len(quartiers_a_visiter), 1), 2),
                "colis_par_etape_moyen": round(len(colis) / max(len(quartiers_a_visiter), 1), 2)
            }
        }

router = APIRouter(prefix="/optimisation-avancee", tags=["Optimisation Avancée"])

@router.post("/parcours-rapide")
def parcours_rapide(
    date_livraison: str = Query(..., description="Date de livraison (YYYY-MM-DD)"),
    db: Session = Depends(get_db)
):
    """Retourne le parcours le plus rapide avec départ du dépôt principal"""
    try:
        date_obj = date.fromisoformat(date_livraison)
    except ValueError:
        raise HTTPException(status_code=400, detail="Format de date invalide")
    
    optim = OptimisationAvancee(db)
    resultat = optim.planifier_tournee_complete(date_obj)
    
    if "error" in resultat:
        raise HTTPException(status_code=404, detail=resultat["error"])
    
    return resultat

@router.get("/meilleur-vehicule")
def meilleur_vehicule_pour_poids(
    poids_total: float = Query(..., description="Poids total en kg"),
    db: Session = Depends(get_db)
):
    """Trouve le meilleur véhicule pour un poids donné"""
    vehicules = db.query(Vehicule).filter(
        Vehicule.disponible == True,
        Vehicule.capacite_kg >= poids_total
    ).order_by(Vehicule.consommation_l_100km.asc()).all()
    
    if not vehicules:
        raise HTTPException(status_code=404, detail="Aucun véhicule disponible")
    
    meilleur = vehicules[0]
    return {
        "poids_total_kg": poids_total,
        "vehicule_recommande": {
            "id": meilleur.id,
            "immatriculation": meilleur.immatriculation,
            "capacite_kg": meilleur.capacite_kg,
            "consommation_l_100km": meilleur.consommation_l_100km,
            "utilisation_capacite": f"{(poids_total / meilleur.capacite_kg * 100):.1f}%"
        }
    }