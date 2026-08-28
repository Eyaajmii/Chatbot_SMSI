import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

class User(Base):
    __tablename__="utilisateurs"
    id=Column(String(100),primary_key=True,default=generate_uuid)
    nom_utilisateur=Column(String(100),unique=True,nullable=False)
    role=Column(String(50),default='Utilisateur',nullable=False)
    service=Column(String(100))
    
    conversations=relationship('Conversation', back_populates='user',cascade="all,delete-orphan")
    def __repr__(self) -> str:
        return f"<User {self.nom_utilisateur} ({self.role})>"

    
    