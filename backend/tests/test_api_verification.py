
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from unittest.mock import AsyncMock

from app.core.database import Base, get_db
from app.core.config import settings
from app.main import app

from app.services.ai_assistant.llm_service import (
    llm_service,
    LLMServiceError,
)

from app.models.employee import Employee
from app.models.delivery import Delivery


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=test_engine)
    test_engine.dispose()


def test_health_endpoint(client):
    response = client.get("/api/v1/health")

    assert response.status_code == 200


def test_employee_list_endpoint(client):
    response = client.get("/api/v1/employees")

    assert response.status_code == 200


def test_delivery_list_endpoint(client):
    response = client.get("/api/v1/deliveries")

    assert response.status_code == 200


def test_dashboard_overview_endpoint(client):
    response = client.get("/api/v1/dashboard/overview")

    assert response.status_code == 200

    data = response.json()

    expected_fields = {
        "total_deliveries",
        "delivered",
        "pending",
        "in_transit",
        "delayed",
        "failed",
        "active_employees",
        "completion_rate",
        "overdue_deliveries",
        "deliveries_requiring_attention",
    }

    assert expected_fields.issubset(data.keys())


def test_api_documentation_available(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200

    paths = response.json()["paths"]

    expected_paths = [
        "/api/v1/health",
        "/api/v1/employees",
        "/api/v1/deliveries",
        "/api/v1/dashboard/overview",
        "/api/v1/assistant/chat",
    ]

    for path in expected_paths:
        assert path in paths

def test_ai_assistant_successful_chat(client, monkeypatch):
    mock_generate = AsyncMock(
        return_value="Here is your delivery overview."
    )

    monkeypatch.setattr(
        llm_service,
        "generate_response",
        mock_generate,
    )

    response = client.post(
        "/api/v1/assistant/chat",
        json={
            "question": "Give me an overview of our delivery operations."
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == "overview"
    assert data["provider"] == settings.LLM_PROVIDER
    assert data["model"] == settings.LLM_MODEL

    assert "DELIVERY OPERATIONS OVERVIEW" in data["answer"]
    assert "Total deliveries: 0" in data["answer"]
    assert "Completion rate: 0.00%" in data["answer"]

    mock_generate.assert_not_awaited()


def test_ai_assistant_llm_fallback(client, monkeypatch):
    monkeypatch.setattr(
        llm_service,
        "generate_response",
        AsyncMock(
            side_effect=LLMServiceError("LLM unavailable")
        ),
    )

    response = client.post(
        "/api/v1/assistant/chat",
        json={
            "question": "Give me an overview of our delivery operations."
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["intent"] == "overview"
    assert "DELIVERY OPERATIONS OVERVIEW" in data["answer"]


def test_ai_assistant_risk_intent(client, monkeypatch):
    monkeypatch.setattr(
        llm_service,
        "generate_response",
        AsyncMock(return_value="Here is the risk report."),
    )

    response = client.post(
        "/api/v1/assistant/chat",
        json={
            "question": "Which deliveries are at high risk?"
        },
    )

    assert response.status_code == 200
    assert response.json()["intent"] == "risk"
    assert "DELIVERY RISK REPORT" in response.json()["answer"]


def test_ai_assistant_recent_intent(client, monkeypatch):
    monkeypatch.setattr(
        llm_service,
        "generate_response",
        AsyncMock(return_value="Here are the latest deliveries."),
    )

    response = client.post(
        "/api/v1/assistant/chat",
        json={
            "question": "Show me the latest deliveries."
        },
    )

    assert response.status_code == 200
    assert response.json()["intent"] == "recent"
    assert "RECENT DELIVERY REPORT" in response.json()["answer"]


def test_ai_assistant_rejects_short_question(client):
    response = client.post(
        "/api/v1/assistant/chat",
        json={"question": "x"},
    )

    assert response.status_code == 422

