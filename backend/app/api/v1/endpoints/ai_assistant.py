
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db

from app.schemas.ai_assistant import (
    AssistantChatRequest,
    AssistantChatResponse,
    ConversationSummary,
    ConversationDetail,
    ConversationMessageResponse,
)

from app.services.ai_assistant.business_instructions import (
    BUSINESS_INSTRUCTIONS,
)

from app.services.ai_assistant.context_builder import (
    logistics_context_builder,
)

from app.services.ai_assistant.conversation_service import (
    conversation_service,
)

from app.services.ai_assistant.llm_service import (
    llm_service,
    LLMServiceError,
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

    history = conversation_service.get_recent_messages(
        db,
        conversation.id,
        limit=10,
    )

    conversation_service.add_message(
        db,
        conversation,
        "user",
        request.question,
    )

    messages = [
        {
            "role": "system",
            "content": BUSINESS_INSTRUCTIONS,
        }
    ]

    for message in history:
        if message.role in {"user", "assistant"}:
            messages.append({
                "role": message.role,
                "content": message.content,
            })

    messages.append({
        "role": "user",
        "content": request.question,
    })

    try:
        answer = await llm_service.generate_with_tools(
            db,
            messages,
        )

    except LLMServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc

    conversation_service.add_message(
        db,
        conversation,
        "assistant",
        answer,
    )

    intent = (
        logistics_context_builder.detect_intent(request.question)
        or "tool_assisted"
    )

    return AssistantChatResponse(
        conversation_id=conversation.id,
        question=request.question,
        intent=intent,
        answer=answer,
        provider=settings.LLM_PROVIDER,
        model=llm_service.model,
    )

@router.get(
    "/conversations",
    response_model=list[ConversationSummary],
)
def get_conversations(
    db: Session = Depends(get_db),
):
    conversations = conversation_service.list_conversations(
        db,
        limit=50,
    )

    results = []

    for conversation in conversations:
        messages = conversation_service.get_all_messages(
            db,
            conversation.id,
        )

        first_user_message = next(
            (message.content for message in messages if message.role == "user"),
            "New chat",
        )

        title = first_user_message.strip().replace("\n", " ")

        if len(title) > 55:
            title = title[:52] + "..."

        results.append(
            ConversationSummary(
                id=conversation.id,
                title=title or "New chat",
                created_at=conversation.created_at.isoformat(),
                updated_at=conversation.updated_at.isoformat(),
            )
        )

    return results


@router.get(
    "/conversations/{conversation_id}",
    response_model=ConversationDetail,
)
def get_conversation_details(
    conversation_id: str,
    db: Session = Depends(get_db),
):
    conversation = conversation_service.get_conversation(
        db,
        conversation_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        )

    messages = conversation_service.get_all_messages(
        db,
        conversation_id,
    )

    return ConversationDetail(
        id=conversation.id,
        messages=[
            ConversationMessageResponse(
                id=message.id,
                role=message.role,
                content=message.content,
                created_at=message.created_at.isoformat(),
            )
            for message in messages
            if message.role in {"user", "assistant"}
        ],
    )


@router.delete(
    "/conversations/{conversation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
):
    conversation = conversation_service.get_conversation(
        db,
        conversation_id,
    )

    if conversation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found.",
        )

    conversation_service.delete_conversation(
        db,
        conversation,
    )
