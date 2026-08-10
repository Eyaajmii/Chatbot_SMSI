import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base

def generate_uuid() -> str:
    return str(uuid.uuid4())
class Message(Base):
    __tablename__="messages"
    id=Column(String,primary_key=True,default=generate_uuid)
    role=Column(String,default='user') #User or chatbot
    contenu=Column(String)
    source=Column(String)
    date_creation=Column(DateTime,server_default=func.now())
    conversation_id=Column(String,ForeignKey("conversations.id"))
    conversation=relationship("Conversation",back_populates="message")
def __repr__(self) -> str:
    return f"<Message {self.contenu} ({self.conversation_id})>"