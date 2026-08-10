import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base
def generate_uuid() -> str:
    return str(uuid.uuid4())
class Conversation(Base):
    __tablename__="conversations"
    id=Column(String,primary_key=True,default=generate_uuid)
    titre=Column(String)
    date_creation=Column(DateTime,server_default=func.now())
    user_id=Column(String,ForeignKey('utilisateurs.id'))
    user=relationship("User",back_populates='conversations')
    message=relationship("Message",back_populates="conversation")
def __repr__(self) -> str:
    return f"<Conversation {self.titre} ({self.user_id})>"