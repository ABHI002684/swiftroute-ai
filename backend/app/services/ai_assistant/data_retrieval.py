
from datetime import datetime, timezone

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.delivery import Delivery
from app.models.employee import Employee
from app.services.delivery_risk import assess_delivery_risk


TERMINAL_STATUSES = {
    "delivered",
    "failed",
    "cancelled",
}


def _normalize_datetime(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


class LogisticsDataRetriever:

    @staticmethod
    def get_delivery_summary(db: Session) -> dict:
        status_rows = db.execute(
            select(
                Delivery.status,
                func.count(Delivery.id),
            ).group_by(Delivery.status)
        ).all()

        status_counts = {
            status: count for status, count in status_rows
        }

        total_deliveries = sum(status_counts.values())

        delivered = status_counts.get("delivered", 0)
        failed = status_counts.get("failed", 0)
        cancelled = status_counts.get("cancelled", 0)

        active_deliveries = total_deliveries - (
            delivered + failed + cancelled
        )

        active_employees = db.scalar(
            select(func.count(Employee.id)).where(
                Employee.is_active.is_(True)
            )
        ) or 0

        completion_rate = (
            round((delivered / total_deliveries) * 100, 2)
            if total_deliveries else 0.0
        )

        now = datetime.now(timezone.utc)

        active_delivery_records = db.scalars(
            select(Delivery).where(
                Delivery.status.notin_(TERMINAL_STATUSES)
            )
        ).all()

        overdue_deliveries = [
            delivery
            for delivery in active_delivery_records
            if (
                delivery.scheduled_delivery is not None
                and _normalize_datetime(
                    delivery.scheduled_delivery
                ) < now
            )
        ]

        return {
            "total_deliveries": total_deliveries,
            "delivered": delivered,
            "failed": failed,
            "cancelled": cancelled,
            "active_deliveries": active_deliveries,
            "status_counts": status_counts,
            "completion_rate": completion_rate,
            "active_employees": active_employees,
            "overdue_deliveries": len(overdue_deliveries),
        }


    @staticmethod
    def get_high_risk_deliveries(
        db: Session,
        limit: int = 10,
        city: str | None = None,
        priority: str | None = None,
        status: str | None = None,
    ) -> list[dict]:
        query = select(Delivery).where(
            Delivery.status.notin_(TERMINAL_STATUSES)
        )

        if city:
            query = query.where(Delivery.city.ilike(city))

        if priority:
            query = query.where(Delivery.priority == priority)

        if status:
            query = query.where(Delivery.status == status)

        deliveries = db.scalars(query).all()
        assessments = []

        for delivery in deliveries:
            risk = assess_delivery_risk(delivery)

            if risk["risk_level"] in {"high", "medium"}:
                assessments.append({
                    "tracking_number": delivery.tracking_number,
                    "city": delivery.city,
                    "status": delivery.status,
                    "priority": delivery.priority,
                    "risk_score": risk["risk_score"],
                    "risk_level": risk["risk_level"],
                    "risk_reasons": risk["risk_reasons"],
                    "recommended_action": risk["recommended_action"],
                })

        assessments.sort(
            key=lambda item: item["risk_score"],
            reverse=True,
        )

        return assessments[:limit]


    @staticmethod
    def get_employee_workload(
            db: Session,
            limit: int = 20,
            city: str | None = None,
            only_assigned: bool = False,
    ) -> list[dict]:
        query = (
            select(
                Employee.employee_code,
                Employee.name,
                Employee.city,
                Employee.is_active,
                func.count(Delivery.id).label("assigned_deliveries"),
                func.sum(
                    case(
                        (Delivery.status == "delivered", 1),
                        else_=0,
                    )
                ).label("delivered"),
            )
            .outerjoin(
                Delivery,
                Employee.id == Delivery.assigned_employee_id,
            )
        )

        if city:
            query = query.where(Employee.city.ilike(city))

        query = query.group_by(
            Employee.id,
            Employee.employee_code,
            Employee.name,
            Employee.city,
            Employee.is_active,
        )

        if only_assigned:
            query = query.having(func.count(Delivery.id) > 0)

        query = (
            query
            .order_by(
                func.count(Delivery.id).desc(),
                Employee.name,
            )
            .limit(limit)
        )

        rows = db.execute(query).all()
        results = []

        for row in rows:
            assigned = row.assigned_deliveries or 0
            delivered = row.delivered or 0

            results.append({
                "employee_code": row.employee_code,
                "name": row.name,
                "city": row.city,
                "is_active": row.is_active,
                "assigned_deliveries": assigned,
                "delivered": delivered,
                "completion_rate": (
                    round((delivered / assigned) * 100, 2)
                    if assigned else 0.0
                ),
            })

        return results

    @staticmethod
    def get_city_statistics(db: Session) -> list[dict]:
        rows = db.execute(
            select(
                Delivery.city,
                func.count(Delivery.id).label(
                    "total_deliveries"
                ),
                func.sum(
                    case(
                        (Delivery.status == "delivered", 1),
                        else_=0,
                    )
                ).label("delivered"),
            )
            .group_by(Delivery.city)
            .order_by(func.count(Delivery.id).desc())
        ).all()

        results = []

        for row in rows:
            total = row.total_deliveries
            delivered = row.delivered or 0

            results.append({
                "city": row.city,
                "total_deliveries": total,
                "delivered": delivered,
                "completion_rate": (
                    round((delivered / total) * 100, 2)
                    if total else 0.0
                ),
            })

        return results


    @staticmethod
    def get_delayed_deliveries_by_city(db: Session) -> list[dict]:
        rows = db.execute(
            select(
                Delivery.city,
                func.count(Delivery.id).label("delayed_deliveries"),
            )
            .where(Delivery.status == "delayed")
            .group_by(Delivery.city)
            .order_by(
                func.count(Delivery.id).desc(),
                Delivery.city.asc(),
            )
        ).all()

        return [
            {
                "city": row.city,
                "delayed_deliveries": row.delayed_deliveries,
            }
            for row in rows
        ]

    @staticmethod
    def get_city_summary(db: Session, city: str) -> dict:
        status_rows = db.execute(
            select(
                Delivery.status,
                func.count(Delivery.id),
            )
            .where(Delivery.city.ilike(city))
            .group_by(Delivery.status)
        ).all()

        status_counts = {
            status: count for status, count in status_rows
        }

        total = sum(status_counts.values())
        delivered = status_counts.get("delivered", 0)
        failed = status_counts.get("failed", 0)
        cancelled = status_counts.get("cancelled", 0)

        active = total - delivered - failed - cancelled
        now = datetime.now(timezone.utc)

        deliveries = db.scalars(
            select(Delivery).where(
                Delivery.city.ilike(city),
                Delivery.status.notin_(TERMINAL_STATUSES),
            )
        ).all()

        overdue = sum(
            1
            for delivery in deliveries
            if (
                delivery.scheduled_delivery is not None
                and _normalize_datetime(
                    delivery.scheduled_delivery
                ) < now
            )
        )

        return {
            "city": city,
            "total_deliveries": total,
            "active_deliveries": active,
            "delivered": delivered,
            "failed": failed,
            "cancelled": cancelled,
            "overdue_deliveries": overdue,
            "completion_rate": (
                round((delivered / total) * 100, 2)
                if total else 0.0
            ),
            "status_counts": status_counts,
        }

    @staticmethod
    def get_filtered_deliveries(
        db: Session,
        city: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        limit: int = 20,
    ) -> list[dict]:
        query = select(Delivery)

        if city:
            query = query.where(Delivery.city.ilike(city))

        if status:
            query = query.where(Delivery.status == status)
        else:
            query = query.where(
                Delivery.status.notin_(TERMINAL_STATUSES)
            )

        if priority:
            query = query.where(Delivery.priority == priority)

        deliveries = db.scalars(
            query
            .order_by(
                Delivery.created_at.desc(),
                Delivery.id.desc(),
            )
            .limit(limit)
        ).all()

        return [
            {
                "tracking_number": delivery.tracking_number,
                "city": delivery.city,
                "status": delivery.status,
                "priority": delivery.priority,
                "scheduled_delivery": (
                    delivery.scheduled_delivery.isoformat()
                    if delivery.scheduled_delivery else None
                ),
            }
            for delivery in deliveries
        ]

    @staticmethod
    def get_recent_deliveries(
        db: Session,
        limit: int = 10,
    ) -> list[dict]:
        rows = db.execute(
            select(
                Delivery,
                Employee.name.label("employee_name"),
                Employee.employee_code.label("employee_code"),
            )
            .outerjoin(
                Employee,
                Delivery.assigned_employee_id == Employee.id,
            )
            .order_by(
                Delivery.created_at.desc(),
                Delivery.id.desc(),
            )
            .limit(limit)
        ).all()

        return [
            {
                "tracking_number": delivery.tracking_number,
                "city": delivery.city,
                "status": delivery.status,
                "priority": delivery.priority,
                "scheduled_delivery": (
                    delivery.scheduled_delivery.isoformat()
                    if delivery.scheduled_delivery else None
                ),
                "created_at": (
                    delivery.created_at.isoformat()
                    if delivery.created_at else None
                ),
                "assigned_employee": employee_name,
                "employee_code": employee_code,
            }
            for delivery, employee_name, employee_code in rows
        ]


logistics_data_retriever = LogisticsDataRetriever()
