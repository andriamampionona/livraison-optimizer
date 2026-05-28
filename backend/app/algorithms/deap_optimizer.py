import random
import numpy as np

from deap import base
from deap import creator
from deap import tools
from deap import algorithms

# =====================================================
# MATRICE DES DISTANCES
# =====================================================
# Exemple :
#
#      A   B   C   D
# A    0   5   8   3
# B    5   0   2   7
# C    8   2   0   4
# D    3   7   4   0
#
# distance_matrix[i][j]
# = distance entre i et j
# =====================================================

distance_matrix = [
    [0, 5, 8, 3],
    [5, 0, 2, 7],
    [8, 2, 0, 4],
    [3, 7, 4, 0]
]

# Nombre total de destinations
NB_CLIENTS = len(distance_matrix)

# =====================================================
# CREATION TYPE FITNESS
# =====================================================
# weights=(-1.0,)
#
# -1 = minimisation
# +1 = maximisation
# =====================================================

creator.create(
    "FitnessMin",
    base.Fitness,
    weights=(-1.0,)
)

# =====================================================
# INDIVIDU
# =====================================================
# Un individu représente une tournée
#
# Exemple :
# [0,2,1,3]
#
# signifie :
# dépôt -> client 0 -> client 2
# -> client 1 -> client 3
# =====================================================

creator.create(
    "Individual",
    list,
    fitness=creator.FitnessMin
)

# =====================================================
# TOOLBOX
# =====================================================

toolbox = base.Toolbox()

# Création aléatoire individu
toolbox.register(
    "indices",
    random.sample,
    range(NB_CLIENTS),
    NB_CLIENTS
)

# Création individu
toolbox.register(
    "individual",
    tools.initIterate,
    creator.Individual,
    toolbox.indices
)

# Population
toolbox.register(
    "population",
    tools.initRepeat,
    list,
    toolbox.individual
)

# =====================================================
# FONCTION COUT
# =====================================================
# Calcule la distance totale
# =====================================================

def evaluate(individual):

    total_distance = 0

    # Parcours de la tournée
    for i in range(len(individual) - 1):

        from_city = individual[i]
        to_city = individual[i + 1]

        total_distance += distance_matrix[from_city][to_city]

    return (total_distance,)

# Enregistrement fonction fitness
toolbox.register("evaluate", evaluate)

# =====================================================
# OPERATEURS GENETIQUES
# =====================================================

# Croisement
toolbox.register(
    "mate",
    tools.cxOrdered
)

# Mutation
toolbox.register(
    "mutate",
    tools.mutShuffleIndexes,
    indpb=0.2
)

# Sélection
toolbox.register(
    "select",
    tools.selTournament,
    tournsize=3
)

# =====================================================
# FONCTION PRINCIPALE
# =====================================================

def run_optimization():

    # Population initiale
    population = toolbox.population(n=100)

    # Nombre générations
    NGEN = 200

    # Probabilité croisement
    CXPB = 0.7

    # Probabilité mutation
    MUTPB = 0.2

    # Lancement algorithme génétique
    algorithms.eaSimple(
        population,
        toolbox,
        cxpb=CXPB,
        mutpb=MUTPB,
        ngen=NGEN,
        verbose=True
    )

    # Meilleur individu
    best_individual = tools.selBest(
        population,
        k=1
    )[0]

    # Distance minimale
    best_distance = evaluate(best_individual)[0]

    return {
        "route": best_individual,
        "distance": best_distance
    }