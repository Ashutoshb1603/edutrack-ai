from fastapi import APIRouter, Depends
from app.schemas.ai import ChatMessage, ChatResponse
from app.services import anthropic_service
from app.services.auth_service import require_student
from app.models.user import User

router = APIRouter(prefix="/ai", tags=["AI Tutor"])


@router.post("/chat", response_model=ChatResponse)
def chat(
    body: ChatMessage,
    student: User = Depends(require_student),
):
    reply = anthropic_service.chat_with_tutor(student.id, body.message)
    return ChatResponse(reply=reply)


@router.post("/chat/clear")
def clear_chat(student: User = Depends(require_student)):
    anthropic_service.clear_chat_history(student.id)
    return {"message": "Chat history cleared"}
