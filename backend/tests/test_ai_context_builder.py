
from app.core.database import SessionLocal
from app.services.ai_assistant.context_builder import (
    logistics_context_builder,
)


def test_intent_detection():
    assert logistics_context_builder.detect_intent(
        "Which deliveries are at high risk?"
    ) == "risk"

    assert logistics_context_builder.detect_intent(
        "Which employees have the highest workload?"
    ) == "employee"

    assert logistics_context_builder.detect_intent(
        "Which city has the most deliveries?"
    ) == "city"

    assert logistics_context_builder.detect_intent(
        "Show me the latest deliveries"
    ) == "recent"

    assert logistics_context_builder.detect_intent(
        "Give me an operational overview"
    ) == "overview"


def test_context_generation():
    db = SessionLocal()

    try:
        context = logistics_context_builder.build_context(
            db,
            "Give me an operational overview",
        )

        assert context["intent"] == "overview"
        assert "delivery_summary" in context

        formatted = logistics_context_builder.format_context(context)

        assert isinstance(formatted, str)
        assert "delivery_summary" in formatted

    finally:
        db.close()
