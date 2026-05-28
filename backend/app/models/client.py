from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base

class Client(Base):
    __tablename__ = "clients"
    
    id = Column(Integer, primary_key=True, index=True)
    nom = Column(String, nullable=False)
    telephone = Column(String)
    adresse = Column(String)
    quartier_id = Column(Integer, ForeignKey("quartiers.id"))
    
    quartier = relationship("Quartier")
    colis = relationship("Colis", back_populates="client")