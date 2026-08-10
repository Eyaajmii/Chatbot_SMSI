import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())

class User(Base):
    __tablename__="utilisateurs"
    id=Column(String,primary_key=True,default=generate_uuid)
    nom_utilisateur=Column(String,unique=True)
    role=Column(String,default='Utilisateur')
    service=Column(String)
    
    conversations=relationship('Conversation', back_populates='user')
   
def __repr__(self) -> str:
    return f"<User {self.nom_utilisateur} ({self.role})>"

    
    