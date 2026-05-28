from sqlalchemy import Boolean, Column, Integer, String, Float
from app.core.database import Base

class Vehicule(Base):
    """
    Table des véhicules de livraison
    """

    __tablename__ = "vehicules"

    # ID unique
    id = Column(Integer, primary_key=True, index=True)

    # Numéro véhicule
    immatriculation = Column(String, nullable=False)

    # Capacité max en kg
    capacite_kg = Column(Float, nullable=False)

    # Consommation carburant
    consommation_l_100km = Column(Float, nullable=False)

    disponible = Column(Boolean, default=True)