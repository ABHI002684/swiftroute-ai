from typing import Literal

from pydantic import BaseModel, Field


class AssistantChatRequest(BaseModel):
    question: str = Field(min_length=2, max_length=2000)
    conversation_id: str | None = None


class AssistantChatResponse(BaseModel):
    conversation_id: str
    question: str
    intent: str
    answer: str
    provider: Literal["local", "cloud", "groq", "openrouter"]
    model: str


class ConversationSummary(BaseModel):
    id: str
    title: str
    created_at: str
    updated_at: str


class ConversationMessageResponse(BaseModel):
    id: int
    role: Literal["user", "assistant"]
    content: str
    created_at: str


class ConversationDetail(BaseModel):
    id: str
    messages: list[ConversationMessageResponse]