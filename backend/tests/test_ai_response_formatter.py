
from app.services.ai_assistant.response_formatter import (
    logistics_response_formatter,
)


def test_overview_formatter():
    context = {
        "intent": "overview",
        "delivery_summary": {
            "total_deliveries": 100,
            "active_deliveries": 70,
            "delivered": 20,
            "failed": 5,
            "cancelled": 5,
            "overdue_deliveries": 10,
            "active_employees": 8,
            "completion_rate": 20.0,
            "status_counts": {
                "pending": 30,
                "delivered": 20,
                "failed": 5,
                "cancelled": 5,
                "in_transit": 40,
            },
        },
    }

    report = logistics_response_formatter.format_report(context)

    assert "Total deliveries: 100" in report
    assert "Active deliveries: 70" in report
    assert "Successfully delivered: 20" in report
    assert "Failed deliveries: 5" in report
    assert "Cancelled deliveries: 5" in report
    assert "Completion rate: 20.00%" in report


def test_empty_overview_formatter():
    context = {
        "intent": "overview",
        "delivery_summary": {},
    }

    report = logistics_response_formatter.format_report(context)

    assert "Delivery overview data is unavailable" in report


def test_risk_formatter():
    context = {
        "intent": "risk",
        "high_risk_deliveries": [
            {
                "tracking_number": "SWR-TEST-001",
                "city": "Delhi",
                "status": "delayed",
                "priority": "urgent",
                "risk_score": 75,
                "risk_level": "high",
                "risk_reasons": ["Delivery is overdue."],
                "recommended_action": "Escalate immediately.",
            }
        ],
    }

    report = logistics_response_formatter.format_report(context)

    assert "SWR-TEST-001" in report
    assert "Risk score: 75/100" in report
    assert "Risk level: high" in report
    assert "Delivery is overdue." in report
    assert "Escalate immediately." in report


def test_empty_risk_formatter():
    context = {
        "intent": "risk",
        "high_risk_deliveries": [],
    }

    report = logistics_response_formatter.format_report(context)

    assert "No medium-risk or high-risk" in report


def test_employee_formatter():
    context = {
        "intent": "employee",
        "employee_workload": [
            {
                "employee_code": "EMP-001",
                "name": "Aarav Verma",
                "city": "Delhi",
                "is_active": True,
                "assigned_deliveries": 20,
                "delivered": 10,
                "completion_rate": 50.0,
            }
        ],
    }

    report = logistics_response_formatter.format_report(context)

    assert "Aarav Verma" in report
    assert "EMP-001" in report
    assert "Assigned deliveries: 20" in report
    assert "Delivered: 10" in report
    assert "Completion rate: 50.00%" in report


def test_empty_employee_formatter():
    context = {
        "intent": "employee",
        "employee_workload": [],
    }

    report = logistics_response_formatter.format_report(context)

    assert "No employee workload records" in report


def test_city_formatter():
    context = {
        "intent": "city",
        "city_statistics": [
            {
                "city": "Delhi",
                "total_deliveries": 100,
                "delivered": 40,
                "completion_rate": 40.0,
            }
        ],
    }

    report = logistics_response_formatter.format_report(context)

    assert "Delhi" in report
    assert "Total deliveries: 100" in report
    assert "Delivered: 40" in report
    assert "Completion rate: 40.00%" in report


def test_empty_city_formatter():
    context = {
        "intent": "city",
        "city_statistics": [],
    }

    report = logistics_response_formatter.format_report(context)

    assert "No city performance records" in report


def test_recent_formatter():
    context = {
        "intent": "recent",
        "recent_deliveries": [
            {
                "tracking_number": "SWR-TEST-002",
                "city": "Mumbai",
                "status": "in_transit",
                "priority": "high",
                "created_at": "2026-11-29T10:00:00",
                "scheduled_delivery": "2026-11-30T10:00:00",
                "assigned_employee": "Priya Sharma",
                "employee_code": "EMP-002",
            }
        ],
    }

    report = logistics_response_formatter.format_report(context)

    assert "SWR-TEST-002" in report
    assert "Mumbai" in report
    assert "Created at: 2026-11-29T10:00:00" in report
    assert "Assigned employee: Priya Sharma" in report


def test_empty_recent_formatter():
    context = {
        "intent": "recent",
        "recent_deliveries": [],
    }

    report = logistics_response_formatter.format_report(context)

    assert "No recent deliveries were found" in report


def test_unknown_intent_formatter():
    context = {"intent": "unknown"}

    report = logistics_response_formatter.format_report(context)

    assert "could not generate a report" in report
