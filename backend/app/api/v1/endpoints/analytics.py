
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Literal

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, case, func, select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.delivery import Delivery
from app.models.employee import Employee
from app.schemas.analytics import (
    AnalyticsOverview,
    AnalyticsResponse,
    CityPerformance,
    DeliveryTrend,
    EmployeePerformance,
    StatusDistribution,
)

router = APIRouter()

STATUSES = [
    "pending",
    "assigned",
    "picked_up",
    "in_transit",
    "delivered",
    "delayed",
    "failed",
    "cancelled",
]

PERIOD_DAYS = {
    "7d": 7,
    "30d": 30,
    "90d": 90,
}


def get_completion_rate(delivered: int, total: int) -> float:
    if total == 0:
        return 0.0

    return round((delivered / total) * 100, 2)


def get_bucket(value: datetime, period: str) -> str:
    if period == "all":
        return value.strftime("%Y-%m")

    return value.strftime("%Y-%m-%d")


@router.get("/overview", response_model=AnalyticsResponse)
def get_analytics_overview(
    period: Literal["7d", "30d", "90d", "all"] = Query(
        default="30d"
    ),
    db: Session = Depends(get_db),
):
    now = datetime.now(timezone.utc)

    start_date = (
        now - timedelta(days=PERIOD_DAYS[period])
        if period in PERIOD_DAYS
        else None
    )

    delivery_filters = []

    if start_date is not None:
        delivery_filters.extend([
            Delivery.created_at >= start_date,
            Delivery.created_at <= now,
        ])

    # Overview metrics

    status_query = (
        select(
            Delivery.status,
            func.count(Delivery.id),
        )
        .where(*delivery_filters)
        .group_by(Delivery.status)
    )

    status_counts = dict(db.execute(status_query).all())

    total_deliveries = sum(status_counts.values())
    delivered = status_counts.get("delivered", 0)

    failed = status_counts.get("failed", 0)
    cancelled = status_counts.get("cancelled", 0)

    active_employees = db.scalar(
        select(func.count(Employee.id)).where(
            Employee.is_active.is_(True)
        )
    ) or 0

    overview = AnalyticsOverview(
        total_deliveries=total_deliveries,
        delivered=delivered,
        failed=failed,
        cancelled=cancelled,
        completion_rate=get_completion_rate(
            delivered,
            total_deliveries,
        ),
        active_employees=active_employees,
    )

    # Delivery status distribution

    status_distribution = [
        StatusDistribution(
            status=status,
            count=status_counts.get(status, 0),
        )
        for status in STATUSES
    ]

    # City-wise performance

    city_query = (
        select(
            Delivery.city,
            func.count(Delivery.id).label("total"),
            func.sum(
                case(
                    (Delivery.status == "delivered", 1),
                    else_=0,
                )
            ).label("delivered"),
        )
        .where(*delivery_filters)
        .group_by(Delivery.city)
        .order_by(func.count(Delivery.id).desc())
    )

    city_rows = db.execute(city_query).all()

    city_performance = [
        CityPerformance(
            city=row.city,
            total_deliveries=row.total,
            delivered=row.delivered or 0,
            completion_rate=get_completion_rate(
                row.delivered or 0,
                row.total,
            ),
        )
        for row in city_rows
    ]

    # Employee performance

    employee_join_conditions = [
        Delivery.assigned_employee_id == Employee.id,
    ]

    if start_date is not None:
        employee_join_conditions.extend([
            Delivery.created_at >= start_date,
            Delivery.created_at <= now,
        ])

    employee_query = (
        select(
            Employee.id,
            Employee.employee_code,
            Employee.name,
            Employee.city,
            func.count(Delivery.id).label("assigned"),
            func.sum(
                case(
                    (Delivery.status == "delivered", 1),
                    else_=0,
                )
            ).label("delivered"),
        )
        .select_from(Employee)
        .outerjoin(
            Delivery,
            and_(*employee_join_conditions),
        )
        .group_by(
            Employee.id,
            Employee.employee_code,
            Employee.name,
            Employee.city,
        )
        .order_by(func.count(Delivery.id).desc())
    )

    employee_rows = db.execute(employee_query).all()

    employee_performance = [
        EmployeePerformance(
            employee_id=row.id,
            employee_code=row.employee_code,
            name=row.name,
            city=row.city,
            assigned_deliveries=row.assigned,
            delivered=row.delivered or 0,
            completion_rate=get_completion_rate(
                row.delivered or 0,
                row.assigned,
            ),
        )
        for row in employee_rows
    ]

    # Daily or monthly delivery trends

    created_query = select(
        Delivery.created_at
    )

    delivered_query = select(
        Delivery.delivered_at
    ).where(
        Delivery.delivered_at.is_not(None)
    )

    if start_date is not None:
        created_query = created_query.where(
            Delivery.created_at >= start_date,
            Delivery.created_at <= now,
        )

        delivered_query = delivered_query.where(
            Delivery.delivered_at >= start_date,
            Delivery.delivered_at <= now,
        )

    created_dates = db.scalars(created_query).all()
    delivered_dates = db.scalars(delivered_query).all()

    trend_data = defaultdict(
        lambda: {"created": 0, "delivered": 0}
    )

    for created_at in created_dates:
        bucket = get_bucket(created_at, period)
        trend_data[bucket]["created"] += 1

    for delivered_at in delivered_dates:
        bucket = get_bucket(delivered_at, period)
        trend_data[bucket]["delivered"] += 1

    delivery_trends = [
        DeliveryTrend(
            period=bucket,
            created=values["created"],
            delivered=values["delivered"],
        )
        for bucket, values in sorted(trend_data.items())
    ]

    return AnalyticsResponse(
        period=period,
        overview=overview,
        status_distribution=status_distribution,
        city_performance=city_performance,
        employee_performance=employee_performance,
        delivery_trends=delivery_trends,
    )
