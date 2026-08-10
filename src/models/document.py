import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())
class Document(Base):
    __tablename__="documents"
    id=Column(String,primary_key=True,default=generate_uuid)
    nom_fichier=Column(String)
    date_ajout=Column(DateTime,server_default=func.now(),nullable=True)
def __repr__(self) -> str:
    return f"<Document {self.nom_fichier} >"