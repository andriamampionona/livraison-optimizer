from fastapi import APIRouter
from app.api.v1.endpoints import clients, colis, optimisation_avancee, quartiers, vehicules, distances, optimisation

router = APIRouter()

router.include_router(clients.router)
router.include_router(colis.router)
router.include_router(quartiers.router)
router.include_router(vehicules.router)
router.include_router(distances.router)
router.include_router(optimisation.router)
router.include_router(optimisation_avancee.router)