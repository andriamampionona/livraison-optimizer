from geopy.geocoders import Nominatim
from geopy.distance import geodesic
from typing import Tuple, Optional
import time

class GeocodingService:
    def __init__(self):
        # Utilisateur agent requis par Nominatim
        self.geolocator = Nominatim(user_agent="livraison_optimizer")
    
    def geocoder_adresse(self, adresse: str) -> Optional[Tuple[float, float]]:
        """Convertit une adresse en coordonnées GPS (latitude, longitude)"""
        try:
            # Attendre un peu pour respecter les limites de l'API
            time.sleep(1)
            location = self.geolocator.geocode(adresse)
            if location:
                return (location.latitude, location.longitude)
            return None
        except Exception as e:
            print(f"Erreur de géocodage pour '{adresse}': {e}")
            return None
    
    def calculer_distance_geodesique(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calcule la distance exacte entre deux points GPS (km)"""
        return geodesic((lat1, lon1), (lat2, lon2)).kilometers
    
    def geocoder_quartier_par_nom(self, nom_quartier: str, ville: str = "Dakar") -> Optional[Tuple[float, float]]:
        """Géocode un quartier par son nom et sa ville"""
        adresse_complete = f"{nom_quartier}, {ville}, Sénégal"
        return self.geocoder_adresse(adresse_complete)
    
    def mettre_a_jour_coordonnees_quartier(self, quartier, adresse: str = None) -> bool:
        """Met à jour les coordonnées d'un quartier"""
        if adresse:
            coords = self.geocoder_adresse(adresse)
        else:
            coords = self.geocoder_quartier_par_nom(quartier.nom)
        
        if coords:
            quartier.latitude, quartier.longitude = coords
            return True
        return False
