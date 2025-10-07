# models.py
from sqlalchemy import Column, Integer, String, Text, ARRAY, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class Disease(Base):
    __tablename__ = "diseases"

    id = Column(Integer, primary_key=True, index=True)
    disease_name = Column(String(100), unique=True, nullable=False)
    disease_type = Column(String(50), nullable=False)
    treatment = Column(Text, nullable=False)
    prevention = Column(Text, nullable=False)
    organic_treatment = Column(Text, nullable=False)
    symptoms = Column(Text)
    affected_plants = Column(ARRAY(String))
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)