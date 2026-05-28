
	# Explication des Algorithmes d'Optimisation dans Votre Code

## Le Problème du Voyageur de Commerce (TSP - Traveling Salesman Problem)

### Qu'est-ce que le TSP ?

Le problème du voyageur de commerce consiste à trouver le chemin le plus court qui permet de visiter un ensemble de villes exactement une fois et de revenir au point de départ.

```
Exemple simple avec 4 villes:
Départ (Dépôt) → Ville A → Ville B → Ville C → Retour au Dépôt

Objectif: Minimiser la distance totale = D→A + A→B + B→C + C→D
```

### Application à notre cas

Dans votre API, le problème est adapté aux livraisons :
- **Le dépôt principal** = point de départ et d'arrivée
- **Les quartiers** = les villes à visiter
- **Les colis** = les livraisons à effectuer
- **Les véhicules** = les voyageurs avec des contraintes de capacité

```
Visualisation:
                    🏠 Dépôt Principal
                         ↓
    Quartier A ← ← ← ← ← → Quartier B
         ↓                     ↓
    Quartier D → → → → → Quartier C
```

## Les Algorithmes Implémentés dans notre Code

### 1. Algorithme Glouton (Nearest Neighbor)

**Fichier**: `app/services/optimisation.py`

```python
def generer_tournee_gloutonne_avec_depot(self, quartiers_indices: List[int]) -> List[int]:
    """Génère une tournée en partant du dépôt, toujours vers le plus proche voisin"""
```

#### Principe de l'algorithme

```
Étape 1: Partir du dépôt
    🏠 Dépôt → Quartier le plus proche (Ouakam)

Étape 2: Du quartier actuel, aller au plus proche non visité
    Ouakam → Almadies (le plus proche)

Étape 3: Répéter jusqu'à avoir visité tous les quartiers
    Almadies → Fann → Gueule Tapée

Étape 4: Retourner au dépôt
    Gueule Tapée → 🏠 Dépôt
```

#### Code expliqué

```python
def generer_tournee_gloutonne_avec_depot(self, quartiers_indices):
    # 1. Trouver l'indice du dépôt
    depot_idx = self.quartier_to_idx[self.depot_id]
    
    # 2. Commencer la tournée au dépôt
    tournee = [depot_idx]
    
    # 3. Ensemble des quartiers non visités
    non_visites = set(quartiers_indices)
    
    # 4. Tant qu'il reste des quartiers à visiter
    while non_visites:
        dernier = tournee[-1]  # Dernier quartier visité
        
        # Trouver le quartier non visité le plus proche
        plus_proche = min(non_visites, 
                         key=lambda x: self.matrice_distances[dernier][x])
        
        tournee.append(plus_proche)
        non_visites.remove(plus_proche)
    
    # 5. Retourner au dépôt
    tournee.append(depot_idx)
    
    return tournee
```

#### Exemple concret avec vos données

```python
# Matrice des distances (exemple simplifié)
distances = {
    (Dépôt, Ouakam): 2.1 km,
    (Dépôt, Almadies): 4.8 km,
    (Dépôt, Fann): 2.4 km,
    (Ouakam, Almadies): 3.5 km,
    (Ouakam, Fann): 5.2 km,
    # ...
}

# Déroulement de l'algorithme:
# 1. Départ Dépôt → plus proche = Ouakam (2.1 km)
# 2. Ouakam → plus proche non visité = Almadies (3.5 km)
# 3. Almadies → plus proche non visité = Fann (2.8 km)
# 4. Retour Dépôt (4.2 km)

# Tournée obtenue: Dépôt → Ouakam → Almadies → Fann → Dépôt
# Distance totale: 2.1 + 3.5 + 2.8 + 4.2 = 12.6 km
```

### 2. Algorithme 2-opt (Optimisation Locale)

**Fichier**: `app/services/optimisation.py`

```python
def optimiser_2opt_avec_depot(self, tournee: List[int]) -> List[int]:
    """Améliore la tournée en inversant des segments"""
```

#### Principe de l'algorithme

L'algorithme 2-opt cherche à éliminer les croisements dans le chemin en inversant des segments.

```
Problème (chemin avec croisement):
    A ----- B
     \     /
      \   /
       \ /
        X
       / \
      /   \
     /     \
    D ----- C

Solution 2-opt (sans croisement):
    A ----- B
    |       |
    |       |
    |       |
    D ----- C
```

#### Visualisation pas à pas

```
Tournée initiale (glouton):
Dépôt → A → D → C → B → Dépôt
(peut contenir des croisements)

2-opt essaie toutes les paires d'arêtes:
Test 1: Inverser [A, D] → [A, C, D, B]
Test 2: Inverser [D, C] → [A, C, D, B]
Test 3: Inverser [C, B] → [A, D, B, C]

Si amélioration → on garde
Répéter jusqu'à plus d'amélioration
```

#### Code expliqué

```python
def optimiser_2opt_avec_depot(self, tournee):
    # Le dépôt est fixe au début et à la fin
    depot_idx = tournee[0]
    milieu = tournee[1:-1]  # Quartiers à optimiser (sans le dépôt)
    
    meilleure = milieu.copy()
    meilleure_distance = self.calculer_distance_totale([depot_idx] + meilleure + [depot_idx])
    amelioree = True
    
    while amelioree:
        amelioree = False
        
        # Pour chaque paire d'arêtes (i, i+1) et (j, j+1)
        for i in range(len(meilleure) - 1):
            for j in range(i + 1, len(meilleure)):
                # Inverser le segment entre i et j
                nouvelle = meilleure.copy()
                nouvelle[i:j+1] = reversed(meilleure[i:j+1])
                
                # Calculer la nouvelle distance
                nouvelle_distance = self.calculer_distance_totale(
                    [depot_idx] + nouvelle + [depot_idx]
                )
                
                # Si amélioration, on garde
                if nouvelle_distance < meilleure_distance - 0.001:
                    meilleure = nouvelle
                    meilleure_distance = nouvelle_distance
                    amelioree = True
                    break
            if amelioree:
                break
    
    return [depot_idx] + meilleure + [depot_idx]
```

#### Exemple concret

```python
# Tournée initiale (glouton)
Dépôt → Gueule Tapée → Almadies → Fann → Ouakam → Dépôt
Distance: 15.8 km

# 2-opt essaie les inversions:
# Inverser [Gueule Tapée, Almadies]
Dépôt → Almadies → Gueule Tapée → Fann → Ouakam → Dépôt
Distance: 14.2 km (amélioration ✓)

# Inverser [Gueule Tapée, Fann]  
Dépôt → Fann → Almadies → Gueule Tapée → Ouakam → Dépôt
Distance: 13.5 km (amélioration ✓)

# Plus d'amélioration possible → résultat final
Dépôt → Ouakam → Almadies → Fann → Gueule Tapée → Dépôt
Distance: 12.6 km (optimal local)
```

### 3. Algorithme de Répartition par Véhicules (Bin Packing)

**Fichier**: `app/services/optimisation.py`

```python
def planifier_tournees(self, date_livraison: date) -> Dict:
    """Répartit les livraisons entre les véhicules selon leur capacité"""
```

#### Principe

```
Problème: Répartir les colis (poids total 167 kg) entre véhicules de capacités différentes

Véhicules disponibles:
- Camion A: 500 kg (consommation 8L/100km)
- Camion B: 1000 kg (consommation 12L/100km)
- Camionnette: 800 kg (consommation 9L/100km)

Solution:
1. Vérifier si un seul véhicule peut tout transporter
2. Sinon, répartir équitablement
3. Choisir le véhicule le plus économe pour chaque tournée
```

#### Code expliqué

```python
def planifier_tournees(self, date_livraison):
    # 1. Calculer les poids par quartier
    poids_par_quartier = {
        'Gueule Tapée': 25.5,
        'Fann': 15.0,
        'Ouakam': 45.0,
        'Almadies': 30.2
    }
    poids_total = sum(poids_par_quartier.values())  # 115.7 kg
    
    # 2. Trouver le meilleur véhicule
    vehicules = sorted(vehicules, key=lambda v: v.capacite_kg, reverse=True)
    
    for vehicule in vehicules:
        if poids_total <= vehicule.capacite_kg:
            # Un seul véhicule suffit
            return [vehicule]
    
    # 3. Répartir entre plusieurs véhicules
    tournees = []
    poids_restant = poids_par_quartier.copy()
    
    for vehicule in vehicules:
        tournee_courante = []
        poids_courant = 0
        
        for quartier, poids in poids_restant.items():
            if poids_courant + poids <= vehicule.capacite_kg:
                tournee_courante.append(quartier)
                poids_courant += poids
                del poids_restant[quartier]
        
        if tournee_courante:
            # Calculer la distance optimisée pour cette tournée
            distance = optimiser_2opt(tournee_courante)
            carburant = (distance * vehicule.consommation_l_100km) / 100
            
            tournees.append({
                'vehicule': vehicule.immatriculation,
                'tournee': tournee_courante,
                'poids': poids_courant,
                'distance': distance,
                'carburant': carburant
            })
    
    return tournees
```

## Comparaison des Algorithmes

| Algorithme | Complexité | Optimalité | Temps d'exécution | Utilisation |
|------------|------------|------------|-------------------|-------------|
| **Glouton** | O(n²) | ~25% sous-optimal | Très rapide | Génération initiale |
| **2-opt** | O(n³) | ~5-10% sous-optimal | Rapide | Amélioration locale |
| **Bin Packing** | O(v × q) | Optimal pour capacité | Rapide | Répartition véhicules |

## Schéma Global de Votre API

```
┌─────────────────────────────────────────────────────────────────┐
│                    DONNÉES D'ENTRÉE                              │
│  - Colis (poids, client, date)                                   │
│  - Clients (nom, quartier)                                       │
│  - Quartiers (nom, coordonnées)                                  │
│  - Véhicules (capacité, consommation)                            │
│  - Distances (entre quartiers)                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              ÉTAPE 1: REGROUPEMENT (Algorithme de regroupement)  │
│  colis_par_quartier = {}                                         │
│  For each colis:                                                 │
│      quartier = client.quartier                                  │
│      colis_par_quartier[quartier].append(colis)                  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              ÉTAPE 2: SÉLECTION DU VÉHÉCULE (Glouton)            │
│  meilleur_vehicule = None                                        │
│  For each vehicule:                                              │
│      if capacite >= poids_total and consommation < min:         │
│          meilleur_vehicule = vehicule                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              ÉTAPE 3: TOURNÉE INITIALE (Nearest Neighbor)        │
│  tournee = [depot]                                               │
│  while non_visites:                                              │
│      plus_proche = min(non_visites, distance)                    │
│      tournee.append(plus_proche)                                 │
│  tournee.append(depot)                                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              ÉTAPE 4: OPTIMISATION (2-opt)                       │
│  while amélioration:                                             │
│      For i in range(n):                                          │
│          For j in range(i+1, n):                                 │
│              if inversion_ameliore():                            │
│                  inverser_segment(i, j)                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              ÉTAPE 5: RÉPARTITION (Bin Packing)                  │
│  For vehicule in vehicules_tries:                                │
│      tournee = []                                                │
│      poids = 0                                                   │
│      For quartier in tournee_optimisee:                          │
│          if poids + poids_quartier <= capacite:                  │
│              tournee.append(quartier)                            │
│              poids += poids_quartier                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    RÉSULTAT FINAL                                 │
│  {                                                               │
│    "distance_totale": 12.6 km,                                   │
│    "vehicule": "AB-123-CD",                                      │
│    "tournee": ["Dépôt", "Ouakam", "Almadies", "Fann", "Dépôt"], │
│    "carburant": 1.0 L,                                           │
│    "temps": 25 minutes                                           │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
```

## Pourquoi Ces Algorithmes Sont-ils Efficaces ?

1. **Glouton + 2-opt** : Solution rapide (glouton) + amélioration locale (2-opt) = bon compromis qualité/temps

2. **Gestion des capacités** : Bin Packing assure que les véhicules ne sont jamais surchargés

3. **Dépôt fixe** : Adapté aux problèmes réels de livraison (entrepôt de départ et retour)

4. **Complexité maîtrisée** : O(n³) permet de traiter des centaines de points en quelques secondes

Votre API implémente donc une solution complète et efficace au problème du voyageur de commerce adapté aux livraisons avec contraintes de capacité ! 🚀
