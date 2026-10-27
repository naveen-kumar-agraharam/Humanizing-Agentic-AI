# chat_schema.py
# Defines the shape of data that goes into and out of our API
# Pydantic automatically validates the incoming JSON for us

from pydantic import BaseModel

class ChatRequest(BaseModel):
    """What the frontend sends to us."""
    message: str

class ChatResponse(BaseModel):
    """What we send back to the frontend."""
    response: str
