from pydantic import BaseModel
from typing import List, Dict

class Message(BaseModel):
    sender: str
    content: str
    metadata: dict
    timestamp: str
    sender_role: str

class Conversation(BaseModel):
    conversation_id: str
    user_id: str
    llm_id: str
    file_id: str
    messages: List[Message]
