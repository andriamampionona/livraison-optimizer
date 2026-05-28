import numpy as np
from typing import List, Dict, Tuple, Optional
from sqlalchemy.orm import Session
from datetime import date
from collections import defaultdict
from math import radians, sin, cos, sqrt, atan2

from app.models.quartier import Quartier
from app.models.client import Client
from app.models.colis import Colis
from app.models.vehicule import Vehicule
from app.models.distance import Distance

class OptimisationLivraison:
    def __init__(self, db: Session):
        self.db = db
        self.matrice_distances = None
        self.quartiers = []
        self.quartier_to_idx = {}
        self.depot_id = None
        
    def trouver_depot(self):
        """Trouve le quartier du dépôt principal"""
        depot = self.db.query(Quartier).filter(Quartier.nom == "Dépôt Principal").first()
        if not depot:
            depot = self.db.query(Quartier).filter(Quartier.nom.ilike("%dépôt%")).first()
        if depot:
            self.depot_id = depot.id
        return self.depot_id
        
    def charger_quartiers(self):
        """Charge tous les quartiers"""
        self.trouver_depot()
        self.quartiers = self.db.query(Quartier).order_by(Quartier.id).all()
        self.quartier_to_idx = {q.id: idx for idx, q in enumerate(self.quartiers)}
        nb_quartiers = len(self.quartiers)
        
        # Initialiser matrice
        self.matrice_distances = np.full((nb_quartiers, nb_quartiers), 0.0)
        
        # Charger distances depuis la base
        distances = self.db.query(Distance).all()
        for dist in distances:
            if dist.origine_id in self.quartier_to_idx and dist.destination_id in self.quartier_to_idx:
                i = self.quartier_to_idx[dist.origine_id]
                j = self.quartier_to_idx[dist.destination_id]
                self.matrice_distances[i][j] = dist.distance_km
                self.matrice_distances[j][i] = dist.distance_km
    
    def get_livraisons_par_quartier(self, date_livraison: date) -> Dict[int, List[Colis]]:
        """Regroupe les colis par quartier pour une date donnée"""
        colis = self.db.query(Colis).filter(
            Colis.date_livraison == date_livraison,
            Colis.statut == "en_attente"
        ).all()
        
        livraisons = defaultdict(list)
        for c in colis:
            if c.client and c.client.quartier_id:
                livraisons[c.client.quartier_id].append(c)
        
        return livraisons
    
    def calculer_poids_par_quartier(self, livraisons: Dict[int, List[Colis]]) -> Dict[int, float]:
        """Calcule le poids total par quartier"""
        return {qid: sum(c.poids for c in colis_list) for qid, colis_list in livraisons.items()}
    
    def generer_tournee_gloutonne(self, quartiers_indices: List[int]) -> List[int]:
        """Génère une tournée avec l'algorithme glouton (Nearest Neighbor) - version simple"""
        if len(quartiers_indices) <= 1:
            return quartiers_indices
        
        non_visites = set(quartiers_indices)
        tournee = [quartiers_indices[0]]
        non_visites.remove(quartiers_indices[0])
        
        while non_visites:
            dernier = tournee[-1]
            plus_proche = min(non_visites, key=lambda x: self.matrice_distances[dernier][x])
            tournee.append(plus_proche)
            non_visites.remove(plus_proche)
        
        return tournee
    
    def generer_tournee_gloutonne_avec_depot(self, quartiers_indices: List[int]) -> List[int]:
        """Génère une tournée avec l'algorithme glouton en partant du dépôt"""
        if not quartiers_indices:
            return []
        
        # Trouver l'indice du dépôt
        depot_idx = None
        if self.depot_id and self.depot_id in self.quartier_to_idx:
            depot_idx = self.quartier_to_idx[self.depot_id]
        
        if depot_idx is None:
            # Si pas de dépôt, utiliser la version simple
            return self.generer_tournee_gloutonne(quartiers_indices)
        
        # Commencer par le dépôt
        non_visites = set(quartiers_indices)
        tournee = [depot_idx]
        
        # Ajouter le plus proche voisin du dépôt
        if non_visites:
            plus_proche = min(non_visites, key=lambda x: self.matrice_distances[depot_idx][x])
            tournee.append(plus_proche)
            non_visites.remove(plus_proche)
        
        # Continuer avec le reste
        while non_visites:
            dernier = tournee[-1]
            plus_proche = min(non_visites, key=lambda x: self.matrice_distances[dernier][x])
            tournee.append(plus_proche)
            non_visites.remove(plus_proche)
        
        # Retourner au dépôt
        if depot_idx not in tournee:
            tournee.append(depot_idx)
        
        return tournee
    
    def optimiser_2opt(self, tournee: List[int]) -> List[int]:
        """Améliore une tournée avec l'algorithme 2-opt - version simple"""
        if len(tournee) <= 3:
            return tournee
        
        meilleure = tournee.copy()
        meilleure_distance = self.calculer_distance_totale(meilleure)
        amelioree = True
        
        while amelioree:
            amelioree = False
            for i in range(1, len(meilleure) - 2):
                for j in range(i + 1, len(meilleure) - 1):
                    nouvelle = meilleure.copy()
                    nouvelle[i:j+1] = reversed(meilleure[i:j+1])
                    nouvelle_distance = self.calculer_distance_totale(nouvelle)
                    
                    if nouvelle_distance < meilleure_distance - 0.001:
                        meilleure = nouvelle
                        meilleure_distance = nouvelle_distance
                        amelioree = True
                        break
                if amelioree:
                    break
        
        return meilleure
    
    def optimiser_2opt_avec_depot(self, tournee: List[int]) -> List[int]:
        """Améliore une tournée avec l'algorithme 2-opt (en gardant le dépôt fixe)"""
        if len(tournee) <= 3:
            return tournee
        
        # Trouver l'indice du dépôt
        depot_idx = None
        if self.depot_id and self.depot_id in self.quartier_to_idx:
            depot_idx = self.quartier_to_idx[self.depot_id]
        
        if depot_idx is None or depot_idx not in tournee:
            return self.optimiser_2opt(tournee)
        
        # Garder le dépôt en première position
        if tournee[0] != depot_idx:
            # Déplacer le dépôt au début
            tournee.remove(depot_idx)
            tournee.insert(0, depot_idx)
        
        # Garder le dépôt aussi à la fin
        if tournee[-1] != depot_idx:
            tournee.append(depot_idx)
        
        milieu = tournee[1:-1]
        
        if len(milieu) <= 2:
            return tournee
        
        meilleure = milieu.copy()
        meilleure_distance = self.calculer_distance_totale([depot_idx] + meilleure + [depot_idx])
        amelioree = True
        
        while amelioree:
            amelioree = False
            for i in range(len(meilleure) - 1):
                for j in range(i + 1, len(meilleure)):
                    nouvelle = meilleure.copy()
                    nouvelle[i:j+1] = reversed(meilleure[i:j+1])
                    nouvelle_distance = self.calculer_distance_totale([depot_idx] + nouvelle + [depot_idx])
                    
                    if nouvelle_distance < meilleure_distance - 0.001:
                        meilleure = nouvelle
                        meilleure_distance = nouvelle_distance
                        amelioree = True
                        break
                if amelioree:
                    break
        
        return [depot_idx] + meilleure + [depot_idx]
    
    def calculer_distance_totale(self, tournee: List[int]) -> float:
        """Calcule la distance totale d'une tournée"""
        if len(tournee) < 2:
            return 0.0
        
        distance = 0.0
        for i in range(len(tournee) - 1):
            distance += self.matrice_distances[tournee[i]][tournee[i + 1]]
        return distance
    
    def calculer_temps_total(self, tournee: List[int]) -> int:
        """Calcule le temps total estimé en minutes"""
        if len(tournee) < 2:
            return 0
        
        temps = 0
        for i in range(len(tournee) - 1):
            dist = self.db.query(Distance).filter(
                Distance.origine_id == self.quartiers[tournee[i]].id,
                Distance.destination_id == self.quartiers[tournee[i + 1]].id
            ).first()
            if dist:
                temps += dist.temps_min
            else:
                temps += int(self.matrice_distances[tournee[i]][tournee[i + 1]] * 2)
        
        return temps
    
    def get_details_tournee(self, tournee_indices: List[int]) -> List[Dict]:
        """Retourne les détails de chaque étape"""
        details = []
        cumul = 0.0
        
        for i, idx in enumerate(tournee_indices):
            quartier = self.quartiers[idx]
            distance_etape = 0.0
            
            if i > 0:
                distance_etape = self.matrice_distances[tournee_indices[i-1]][idx]
                cumul += distance_etape
            
            nom_quartier = quartier.nom
            if self.depot_id and quartier.id == self.depot_id:
                if i == 0:
                    nom_quartier = "🏠 Dépôt Principal (Départ)"
                elif i == len(tournee_indices) - 1:
                    nom_quartier = "🏠 Dépôt Principal (Retour)"
                else:
                    nom_quartier = "🏠 Dépôt Principal"
            
            details.append({
                "quartier_id": quartier.id,
                "quartier_nom": nom_quartier,
                "ordre": i + 1,
                "distance_km": round(distance_etape, 2),
                "cumul_km": round(cumul, 2)
            })
        
        return details
    
    def planifier_tournees(self, date_livraison: date) -> Dict:
        """Planifie les tournées complètes"""
        self.charger_quartiers()
        
        # Récupérer les livraisons
        livraisons = self.get_livraisons_par_quartier(date_livraison)
        
        if not livraisons:
            return {"error": f"Aucune livraison trouvée pour le {date_livraison}"}
        
        # Charger les véhicules disponibles
        vehicules = self.db.query(Vehicule).filter(Vehicule.disponible == True).all()
        
        if not vehicules:
            return {"error": "Aucun véhicule disponible"}
        
        # Calculer les poids par quartier
        poids_par_quartier = self.calculer_poids_par_quartier(livraisons)
        quartiers_a_visiter = list(livraisons.keys())
        
        # Convertir en indices
        quartiers_indices = [self.quartier_to_idx[qid] for qid in quartiers_a_visiter if qid in self.quartier_to_idx]
        
        # Optimiser la tournée principale (avec dépôt)
        tournee_optimisee = self.generer_tournee_gloutonne_avec_depot(quartiers_indices)
        tournee_optimisee = self.optimiser_2opt_avec_depot(tournee_optimisee)
        
        # Répartir entre les véhicules
        tournees_vehicules = []
        poids_restant = poids_par_quartier.copy()
        depot_idx = self.quartier_to_idx.get(self.depot_id, -1)
        
        for vehicule in vehicules:
            tournee_courante = []
            poids_courant = 0.0
            
            for quartier_idx in tournee_optimisee:
                if quartier_idx == depot_idx:
                    continue
                quartier_id = self.quartiers[quartier_idx].id
                if quartier_id not in poids_restant:
                    continue
                    
                poids_quartier = poids_restant[quartier_id]
                
                if poids_courant + poids_quartier <= vehicule.capacite_kg + 0.001:
                    tournee_courante.append(quartier_idx)
                    poids_courant += poids_quartier
                    del poids_restant[quartier_id]
            
            if tournee_courante:
                # Ajouter le dépôt au début et à la fin
                if depot_idx != -1:
                    tournee_avec_depot = [depot_idx] + tournee_courante + [depot_idx]
                else:
                    tournee_avec_depot = tournee_courante
                    
                distance = self.calculer_distance_totale(tournee_avec_depot)
                temps = self.calculer_temps_total(tournee_avec_depot)
                carburant = (distance * vehicule.consommation_l_100km) / 100
                
                tournees_vehicules.append({
                    "vehicule_id": vehicule.id,
                    "immatriculation": vehicule.immatriculation,
                    "capacite_kg": vehicule.capacite_kg,
                    "tournee": [self.quartiers[idx].id for idx in tournee_avec_depot],
                    "tournee_noms": [self.quartiers[idx].nom if self.quartiers[idx].id != self.depot_id else "🏠 Dépôt Principal" for idx in tournee_avec_depot],
                    "poids_total": round(poids_courant, 2),
                    "distance_km": round(distance, 2),
                    "consommation_l": round(carburant, 2),
                    "temps_min": temps
                })
            
            if not poids_restant:
                break
        
        # Calculer les totaux
        distance_totale = sum(v["distance_km"] for v in tournees_vehicules)
        carburant_total = sum(v["consommation_l"] for v in tournees_vehicules)
        temps_total = sum(v["temps_min"] for v in tournees_vehicules)
        total_colis = sum(len(livraisons.get(qid, [])) for qid in livraisons.keys())
        
        return {
            "date_livraison": date_livraison,
            "total_colis": total_colis,
            "total_clients": len(set(c.client_id for c in self.db.query(Colis).filter(Colis.date_livraison == date_livraison).all())),
            "total_quartiers": len(quartiers_a_visiter),
            "distance_totale_km": round(distance_totale, 2),
            "tournees": tournees_vehicules,
            "carburant_total_l": round(carburant_total, 2),
            "temps_total_min": temps_total
        }
