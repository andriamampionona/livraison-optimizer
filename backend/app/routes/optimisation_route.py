from fastapi import APIRouter
from app.algorithms.deap_optimizer import run_optimization

router = APIRouter()

@router.get("/optimize")
def optimize_route():

    """
    Lance l'algorithme génétique
    et retourne la meilleure tournée
    """

    result = run_optimization()

    return {
        "success": True,
        "data": result
    }