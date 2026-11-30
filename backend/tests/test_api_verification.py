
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
        "generate_with_tools",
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
    assert data["model"] == llm_service.model
    assert data["answer"] == "Here is your delivery overview."
    assert data["conversation_id"]

    mock_generate.assert_awaited_once()



def test_ai_assistant_llm_fallback(client, monkeypatch):
    monkeypatch.setattr(
        llm_service,
        "generate_with_tools",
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

    assert response.status_code == 502
    assert response.json()["detail"] == "LLM unavailable"


def test_ai_assistant_risk_intent(client, monkeypatch):
    mock_generate = AsyncMock(
        return_value="Here is the risk report."
    )

    monkeypatch.setattr(
        llm_service,
        "generate_with_tools",
        mock_generate,
    )

    response = client.post(
        "/api/v1/assistant/chat",
        json={
            "question": "Which deliveries are at high risk?"
        },
    )

    assert response.status_code == 200
    assert response.json()["intent"] == "risk"
    assert response.json()["answer"] == "Here is the risk report."

    mock_generate.assert_awaited_once()


def test_ai_assistant_recent_intent(client, monkeypatch):
    mock_generate = AsyncMock(
        return_value="Here are the latest deliveries."
    )

    monkeypatch.setattr(
        llm_service,
        "generate_with_tools",
        mock_generate,
    )

    response = client.post(
        "/api/v1/assistant/chat",
        json={
            "question": "Show me the latest deliveries."
        },
    )

    assert response.status_code == 200
    assert response.json()["intent"] == "recent"
    assert response.json()["answer"] == "Here are the latest deliveries."

    mock_generate.assert_awaited_once()



def test_ai_assistant_rejects_short_question(client):
    response = client.post(
        "/api/v1/assistant/chat",
        json={"question": "x"},
    )

    assert response.status_code == 422

