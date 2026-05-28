from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.database import Base, engine
from app.api.v1.router import router

# Créer les tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API d'Optimisation de Livraison",
    description="API pour la gestion et l'optimisation des tournées de livraison",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routes
app.include_router(router, prefix="/api/v1")

@app.get("/")
def root():
    return {
        "message": "API d'Optimisation de Livraison",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "clients": "/api/v1/clients",
            "colis": "/api/v1/colis",
            "quartiers": "/api/v1/quartiers",
            "vehicules": "/api/v1/vehicules",
            "distances": "/api/v1/distances",
            "optimisation": "/api/v1/optimisation"
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}