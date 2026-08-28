import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())
class LogEvenement(Base):
    __tablename__ = "log_evenements"

    id = Column(String(36), primary_key=True,default=generate_uuid)
    timestamp = Column(DateTime, server_default=func.now(),nullable=False)
    question = Column(String, nullable=False)
    reponse = Column(String)
    theme_associe = Column(String(100)) # ex: "Mots de passe", "Gestion des incidents"
    est_reponse_sourcee = Column(Boolean,default=False)
    sans_reponse_fiable = Column(Boolean,default=False) 
    
    user_id = Column(String(36), ForeignKey("utilisateurs.id"), nullable=True)
    def __repr__(self) -> str:
        return f"<LogEvenement {self.question} ({self.timestamp})>"