import requests
import json

BASE_URL = "http://localhost:8000/api/v1"

print("🗑️  Nettoyage des données existantes...")

# 1. Supprimer les colis
colis = requests.get(f"{BASE_URL}/colis/").json()
for c in colis:
    requests.delete(f"{BASE_URL}/colis/{c['id']}")
    print(f"  Supprimé colis {c['reference']}")

# 2. Supprimer les clients
clients = requests.get(f"{BASE_URL}/clients/").json()
for c in clients:
    requests.delete(f"{BASE_URL}/clients/{c['id']}")
    print(f"  Supprimé client {c['nom']}")

# 3. Supprimer les distances
distances = requests.get(f"{BASE_URL}/distances/").json()
for d in distances:
    requests.delete(f"{BASE_URL}/distances/{d['id']}")
    print(f"  Supprimé distance {d['id']}")

# 4. Supprimer les véhicules
vehicules = requests.get(f"{BASE_URL}/vehicules/").json()
for v in vehicules:
    requests.delete(f"{BASE_URL}/vehicules/{v['id']}")
    print(f"  Supprimé véhicule {v['immatriculation']}")

# 5. Supprimer les quartiers (garder un seul Centre Ville)
quartiers = requests.get(f"{BASE_URL}/quartiers/").json()
for q in quartiers:
    if q['id'] != 1:  # Garder l'ID 1
        requests.delete(f"{BASE_URL}/quartiers/{q['id']}")
        print(f"  Supprimé quartier {q['nom']}")

print("\n✅ Nettoyage terminé")
print("\n📦 Création des nouvelles données...")

# 6. Créer les quartiers propres
quartiers_propres = [
    {"nom": "Centre Ville", "latitude": 14.6937, "longitude": -17.4441, "code_postal": "10000"},
    {"nom": "Gueule Tapée", "latitude": 14.6820, "longitude": -17.4595, "code_postal": "11000"},
    {"nom": "Fann", "latitude": 14.6820, "longitude": -17.4820, "code_postal": "12000"},
    {"nom": "Ouakam", "latitude": 14.7217, "longitude": -17.4931, "code_postal": "13000"},
    {"nom": "Almadies", "latitude": 14.7408, "longitude": -17.5332, "code_postal": "14000"},
]

quartier_ids = []
for q in quartiers_propres:
    response = requests.post(f"{BASE_URL}/quartiers/", json=q)
    if response.status_code == 201:
        data = response.json()
        quartier_ids.append(data['id'])
        print(f"  ✓ {q['nom']} créé (id: {data['id']})")

# 7. Calculer les distances
print("\n📍 Calcul des distances...")
response = requests.post(f"{BASE_URL}/distances/calculer-toutes")
if response.status_code == 200:
    print(f"  {response.json()['message']}")

# 8. Créer les clients
clients_data = [
    {"nom": "Sénégal Express", "telephone": "771234567", "quartier_id": quartier_ids[0]},
    {"nom": "Dakar Logistique", "telephone": "772345678", "quartier_id": quartier_ids[1]},
    {"nom": "Afrique Transport", "telephone": "773456789", "quartier_id": quartier_ids[2]},
    {"nom": "SODIDA", "telephone": "774567890", "quartier_id": quartier_ids[3]},
    {"nom": "CARGILL", "telephone": "775678901", "quartier_id": quartier_ids[4]},
]

client_ids = []
for c in clients_data:
    response = requests.post(f"{BASE_URL}/clients/", json=c)
    if response.status_code == 201:
        data = response.json()
        client_ids.append(data['id'])
        print(f"  ✓ {c['nom']} créé (id: {data['id']})")

# 9. Créer les véhicules
vehicules_data = [
    {"immatriculation": "AB-123-CD", "capacite_kg": 500, "consommation_l_100km": 8},
    {"immatriculation": "EF-456-GH", "capacite_kg": 1000, "consommation_l_100km": 12},
    {"immatriculation": "IJ-789-KL", "capacite_kg": 2000, "consommation_l_100km": 15},
]

for v in vehicules_data:
    response = requests.post(f"{BASE_URL}/vehicules/", json=v)
    if response.status_code == 201:
        print(f"  ✓ {v['immatriculation']} créé")

# 10. Créer les colis
colis_data = [
    {"reference": "COL-001", "poids": 25.5, "volume": 0.3, "date_livraison": "2024-12-20", "client_id": client_ids[0]},
    {"reference": "COL-002", "poids": 15.0, "volume": 0.2, "date_livraison": "2024-12-20", "client_id": client_ids[1]},
    {"reference": "COL-003", "poids": 45.0, "volume": 0.5, "date_livraison": "2024-12-20", "client_id": client_ids[2]},
    {"reference": "COL-004", "poids": 30.2, "volume": 0.4, "date_livraison": "2024-12-20", "client_id": client_ids[3]},
    {"reference": "COL-005", "poids": 10.8, "volume": 0.15, "date_livraison": "2024-12-20", "client_id": client_ids[4]},
]

for c in colis_data:
    response = requests.post(f"{BASE_URL}/colis/", json=c)
    if response.status_code == 201:
        print(f"  ✓ {c['reference']} créé")

print("\n" + "="*60)
print("✅ RECRÉATION TERMINÉE")
print("="*60)

# 11. Tester l'optimisation
print("\n🔄 Test d'optimisation...")
response = requests.post(
    f"{BASE_URL}/optimisation/tournee",
    json={"date_livraison": "2024-12-20", "methode": "2opt"}
)

if response.status_code == 200:
    result = response.json()
    print(f"\n📊 Résultats de l'optimisation:")
    print(f"  Distance totale: {result['distance_totale_km']} km")
    print(f"  Nombre d'étapes: {result['nb_etapes']}")
    print(f"  Durée estimée: {result['duree_estimee_min']} minutes")
    print(f"\n  Tournée:")
    for detail in result['tournee_details']:
        print(f"    {detail['ordre']}. {detail['quartier_nom']} (cumul: {detail['cumul_km']} km)")
else:
    print(f"  ✗ Erreur: {response.text}")

