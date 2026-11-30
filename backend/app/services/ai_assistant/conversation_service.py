from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.conversation import Conversation, ConversationMessage


class ConversationService:

    @staticmethod
    def create_conversation(db: Session) -> Conversation:
        conversation = Conversation()
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        return conversation

    @staticmethod
    def get_conversation(
        db: Session,
        conversation_id: str,
    ) -> Conversation | None:
        return (
            db.query(Conversation)
            .filter(Conversation.id == conversation_id)
            .first()
        )

    @staticmethod
    def add_message(
        db: Session,
        conversation: Conversation,
        role: str,
        content: str,
    ) -> ConversationMessage:
        message = ConversationMessage(
            conversation_id=conversation.id,
            role=role,
            content=content,
        )

        conversation.updated_at = datetime.now(timezone.utc)

        db.add(message)
        db.commit()
        db.refresh(message)

        return message

    @staticmethod
    def get_recent_messages(
        db: Session,
        conversation_id: str,
        limit: int = 10,
    ) -> list[ConversationMessage]:
        messages = (
            db.query(ConversationMessage)
            .filter(
                ConversationMessage.conversation_id == conversation_id
            )
            .order_by(ConversationMessage.created_at.desc())
            .limit(limit)
            .all()
        )

        return list(reversed(messages))

    @staticmethod
    def list_conversations(
        db: Session,
        limit: int = 20,
    ) -> list[Conversation]:
        return (
            db.query(Conversation)
            .order_by(Conversation.updated_at.desc())
            .limit(limit)
            .all()
        )

    @staticmethod
    def delete_conversation(
        db: Session,
        conversation: Conversation,
    ) -> None:
        db.delete(conversation)
        db.commit()

    @staticmethod
    def get_all_messages(
        db: Session,
        conversation_id: str,
    ) -> list[ConversationMessage]:
        return (
            db.query(ConversationMessage)
            .filter(
                ConversationMessage.conversation_id == conversation_id
            )
            .order_by(ConversationMessage.created_at.asc())
            .all()
        )


conversation_service = ConversationService()