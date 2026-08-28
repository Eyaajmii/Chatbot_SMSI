import uuid
from sqlalchemy import *
from sqlalchemy.orm import *
from database.database import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


class Message(Base):
    __tablename__ = "messages"
    id = Column(String(100), primary_key=True, default=generate_uuid)
    role = Column(String(20), default="user", nullable=False)  # User or chatbot
    contenu = Column(String, nullable=False)
    source = Column(String)
    date_creation = Column(DateTime, server_default=func.now(), nullable=False)
    conversation_id = Column(String(36), ForeignKey("conversations.id"), nullable=False)
    conversation = relationship("Conversation", back_populates="messages")
    def __repr__(self) -> str:
        return f"<Message {self.contenu} ({self.conversation_id})>"
