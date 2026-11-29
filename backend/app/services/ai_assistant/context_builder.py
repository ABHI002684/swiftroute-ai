
import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.delivery import Delivery
from app.services.ai_assistant.data_retrieval import (
    logistics_data_retriever,
)


STATUS_ALIASES = {
    "in transit": "in_transit",
    "in-transit": "in_transit",
    "picked up": "picked_up",
    "picked-up": "picked_up",
    "pending": "pending",
    "assigned": "assigned",
    "delayed": "delayed",
    "delivered": "delivered",
    "failed": "failed",
    "cancelled": "cancelled",
    "canceled": "cancelled",
}

PRIORITY_ALIASES = {
    "urgent": "urgent",
    "high priority": "high",
    "normal priority": "normal",
    "normal": "normal",
    "low priority": "low",
    "low": "low",
}

INTENT_KEYWORDS = {
    "risk": ["risk", "risky", "at risk", "critical", "high-risk"],
    "employee": [
        "employee", "employees", "staff", "workload",
        "worker", "delivery person", "assigned to",
    ],
    "recent": ["recent", "latest", "newest", "recently created"],
    "city": ["city", "cities", "location", "region", "city-wise"],
    "overview": [
        "overview", "summary", "performance", "statistics",
        "total", "overall",
    ],
}


class LogisticsContextBuilder:

    @staticmethod
    def detect_intent(question: str) -> str | None:
        normalized = question.casefold()

        for intent, keywords in INTENT_KEYWORDS.items():
            if any(keyword in normalized for keyword in keywords):
                return intent

        return None

    @staticmethod
    def resolve_city(db: Session, text: str) -> str | None:
        cities = db.scalars(
            select(Delivery.city).distinct()
        ).all()

        matches = [
            city for city in cities
            if city and city.casefold() in text.casefold()
        ]

        return max(matches, key=len) if matches else None

    @staticmethod
    def resolve_status(text: str) -> str | None:
        normalized = text.casefold()

        for alias, status in STATUS_ALIASES.items():
            if alias in normalized:
                return status

        return None

    @staticmethod
    def resolve_priority(text: str) -> str | None:
        normalized = text.casefold()

        for alias, priority in PRIORITY_ALIASES.items():
            if alias in normalized:
                return priority

        return None

    @staticmethod
    def build_context(
        db: Session,
        question: str,
        history: list | None = None,
    ) -> dict:
        history = history or []

        previous_user_messages = [
            message.content
            for message in history
            if message.role == "user"
        ]

        previous_text = " ".join(previous_user_messages)

        city = (
            LogisticsContextBuilder.resolve_city(db, question)
            or LogisticsContextBuilder.resolve_city(db, previous_text)
        )

        status = (
            LogisticsContextBuilder.resolve_status(question)
            or LogisticsContextBuilder.resolve_status(previous_text)
        )

        priority = (
            LogisticsContextBuilder.resolve_priority(question)
            or LogisticsContextBuilder.resolve_priority(previous_text)
        )

        current_intent = LogisticsContextBuilder.detect_intent(question)

        previous_intents = [
            LogisticsContextBuilder.detect_intent(message)
            for message in previous_user_messages
        ]

        previous_intent = next(
            (
                intent for intent in reversed(previous_intents)
                if intent and intent != "city"
            ),
            None,
        )

        intent = current_intent or previous_intent

        if intent == "city" or (city and intent in (None, "overview")):
            intent = "city_detail"

        if status or priority:
            if intent not in {"risk", "employee"}:
                intent = "filtered_deliveries"

        if intent is None:
            intent = "overview"

        context = {
            "intent": intent,
            "question": question,
            "city": city,
            "status": status,
            "priority": priority,
        }

        if intent == "risk":
            context["high_risk_deliveries"] = (
                logistics_data_retriever.get_high_risk_deliveries(
                    db,
                    limit=10,
                    city=city,
                    priority=priority,
                    status=status,
                )
            )

        elif intent == "employee":
            context["employee_workload"] = (
                logistics_data_retriever.get_employee_workload(
                    db,
                    limit=20,
                    city=city,
                )
            )

        elif intent == "filtered_deliveries":
            context["filtered_deliveries"] = (
                logistics_data_retriever.get_filtered_deliveries(
                    db,
                    city=city,
                    status=status,
                    priority=priority,
                )
            )

        elif intent == "city_detail":
            if city:
                context["city_summary"] = (
                    logistics_data_retriever.get_city_summary(
                        db,
                        city,
                    )
                )
            else:
                context["city_statistics"] = (
                    logistics_data_retriever.get_city_statistics(db)
                )

        elif intent == "city":
            context["city_statistics"] = (
                logistics_data_retriever.get_city_statistics(db)
            )

        elif intent == "recent":
            context["recent_deliveries"] = (
                logistics_data_retriever.get_recent_deliveries(
                    db,
                    limit=10,
                )
            )

        else:
            context["delivery_summary"] = (
                logistics_data_retriever.get_delivery_summary(db)
            )

        return context

    @staticmethod
    def format_context(context: dict) -> str:
        return json.dumps(context, indent=2, default=str)


logistics_context_builder = LogisticsContextBuilder()
