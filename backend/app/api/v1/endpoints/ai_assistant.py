
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.schemas.ai_assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
)
from app.services.ai_assistant.context_builder import (
    logistics_context_builder,
)
from app.services.ai_assistant.response_formatter import (
    logistics_response_formatter,
)
from app.services.ai_assistant.conversation_service import (
    conversation_service,
)


router = APIRouter()


@router.post(
    "/chat",
    response_model=AssistantChatResponse,
)
async def chat_with_assistant(
    request: AssistantChatRequest,
    db: Session = Depends(get_db),
):
    if request.conversation_id:
        conversation = conversation_service.get_conversation(
            db,
            request.conversation_id,
        )

        if conversation is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found.",
            )
    else:
        conversation = conversation_service.create_conversation(db)

    # Retrieve previous messages before saving the current question.
    history = conversation_service.get_recent_messages(
        db,
        conversation.id,
        limit=10,
    )

    # Resolve current question using previous conversation context.
    context = logistics_context_builder.build_context(
        db,
        request.question,
        history=history,
    )

    # Save the current user question.
    conversation_service.add_message(
        db,
        conversation,
        "user",
        request.question,
    )

    # Generate a deterministic operational report.
    answer = logistics_response_formatter.format_report(context)

    # Save the assistant response.
    conversation_service.add_message(
        db,
        conversation,
        "assistant",
        answer,
    )

    return AssistantChatResponse(
        conversation_id=conversation.id,
        question=request.question,
        intent=context["intent"],
        answer=answer,
        provider=settings.LLM_PROVIDER,
        model=settings.LLM_MODEL,
    )
