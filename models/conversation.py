import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base
def generate_uuid() -> str:
    return str(uuid.uuid4())
class Conversation(Base):
    __tablename__="conversations"
    id=Column(String(100),primary_key=True,default=generate_uuid)
    titre=Column(String(255))
    date_creation=Column(DateTime,server_default=func.now(),nullable=False)
    user_id=Column(String(100),ForeignKey('utilisateurs.id'),nullable=False)
    user=relationship("User",back_populates='conversations')
    messages=relationship("Message",back_populates="conversation",cascade="all,delete-orphan")
    
    def __repr__(self) -> str:
        return f"<Conversation {self.titre} ({self.user_id})>"