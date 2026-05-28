from sqlalchemy import Column, Integer, String, Float
from app.core.database import Base

class Quartier(Base):
    __tablename__ = "quartiers"
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    code_postal = Column(String, nullable=True)