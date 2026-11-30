
from app.core.database import SessionLocal
from app.services.ai_assistant.data_retrieval import (
    logistics_data_retriever,
)


def test_logistics_data_retrieval():
    db = SessionLocal()

    try:
        summary = logistics_data_retriever.get_delivery_summary(db)
        risks = logistics_data_retriever.get_high_risk_deliveries(db)
        employees = logistics_data_retriever.get_employee_workload(db)
        cities = logistics_data_retriever.get_city_statistics(db)
        recent = logistics_data_retriever.get_recent_deliveries(db)

        assert summary["total_deliveries"] >= 0
        assert summary["active_employees"] >= 0
        assert isinstance(summary["status_counts"], dict)
        assert isinstance(risks, list)
        assert isinstance(employees, list)
        assert isinstance(cities, list)
        assert isinstance(recent, list)

    finally:
        db.close()


def test_delayed_deliveries_are_aggregated_by_city():
    db = SessionLocal()

    try:
        results = (
            logistics_data_retriever
            .get_delayed_deliveries_by_city(db)
        )

        assert isinstance(results, list)

        counts = [
            item["delayed_deliveries"]
            for item in results
        ]

        assert counts == sorted(counts, reverse=True)

        for item in results:
            assert item["city"] is not None
            assert item["delayed_deliveries"] > 0

    finally:
        db.close()


def test_employee_workload_only_returns_assigned_employees():
    db = SessionLocal()

    try:
        employees = (
            logistics_data_retriever.get_employee_workload(
                db,
                only_assigned=True,
            )
        )

        assert all(
            employee["assigned_deliveries"] > 0
            for employee in employees
        )

    finally:
        db.close()
