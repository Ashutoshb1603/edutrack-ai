from pydantic import BaseModel


class ChatMessage(BaseModel):
    message: str


class ChatResponse(BaseModel):
    reply: str


class AIEvaluation(BaseModel):
    score: float
    feedback: str
