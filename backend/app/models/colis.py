from sqlalchemy import Column, Integer, Float, Date, ForeignKey, String
from sqlalchemy.orm import relationship
from app.core.database import Base

class Colis(Base):
    __tablename__ = "colis"
    
    id = Column(Integer, primary_key=True, index=True)
    reference = Column(String, unique=True, nullable=False)
    poids = Column(Float, nullable=False)
    volume = Column(Float)
    date_livraison = Column(Date, nullable=False)
    statut = Column(String, default="en_attente")
    client_id = Column(Integer, ForeignKey("clients.id"))
    
    client = relationship("Client", back_populates="colis")