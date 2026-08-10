import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())
class LogEvenement(Base):
    __tablename__ = "log_evenements"

    id = Column(Integer, primary_key=True,default=generate_uuid)
    timestamp = Column(DateTime, server_default=func.now())
    question = Column(String, nullable=False)
    reponse = Column(String)
    theme_associe = Column(String) # ex: "Mots de passe", "Gestion des incidents"
    est_reponse_sourcee = Column(Boolean)
    sans_reponse_fiable = Column(Boolean) 
    
    user_id = Column(Integer, ForeignKey("utilisateurs.id"), nullable=True)
def __repr__(self) -> str:
    return f"<LogEvenement {self.question} ({self.timestamp})>"
