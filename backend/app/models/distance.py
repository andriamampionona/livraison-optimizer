from sqlalchemy import Column, Integer, Float, ForeignKey, UniqueConstraint
from app.core.database import Base

class Distance(Base):
    __tablename__ = "distances"
    
    id = Column(Integer, primary_key=True, index=True)
    origine_id = Column(Integer, ForeignKey("quartiers.id"), nullable=False)
    destination_id = Column(Integer, ForeignKey("quartiers.id"), nullable=False)
    distance_km = Column(Float, nullable=False)
    temps_min = Column(Integer, nullable=False)
    
    __table_args__ = (
        UniqueConstraint('origine_id', 'destination_id', name='unique_distance_pair'),
    )