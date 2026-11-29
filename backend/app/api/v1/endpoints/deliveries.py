
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.delivery import Delivery
from app.models.employee import Employee
from app.models.delivery_event import DeliveryEvent
from app.services.delivery_risk import assess_delivery_risk
from app.schemas.delivery_risk import DeliveryRiskResponse
from app.schemas.delivery_event import DeliveryEventResponse
from app.schemas.delivery import (
    DeliveryCreate,
    DeliveryUpdate,
    DeliveryResponse,
)

router = APIRouter()


def record_delivery_event(
    db: Session,
    delivery: Delivery,
    event_type: str,
    description: str,
    old_status: str | None = None,
    new_status: str | None = None,
    employee_id: int | None = None,
    employee_name: str | None = None,
):
    if employee_id is not None and employee_name is None:
        employee = db.get(Employee, employee_id)
        if employee is not None:
            employee_name = employee.name

    db.add(
        DeliveryEvent(
            delivery_id=delivery.id,
            event_type=event_type,
            description=description,
            old_status=old_status,
            new_status=new_status,
            employee_id=employee_id,
            employee_name=employee_name,
        )
    )

def validate_employee_assignment(
    db: Session,
    employee_id: int,
    delivery_city: str,
):
    employee = db.get(Employee, employee_id)

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Assigned employee not found",
        )

    if not employee.is_active:
        raise HTTPException(
            status_code=409,
            detail="Cannot assign delivery to an inactive employee",
        )

    if employee.city.casefold() != delivery_city.casefold():
        raise HTTPException(
            status_code=409,
            detail="Employee and delivery must belong to the same city",
        )

    return employee


@router.post(
    "",
    response_model=DeliveryResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_delivery(
    delivery_data: DeliveryCreate,
    db: Session = Depends(get_db),
):
    existing = db.scalar(
        select(Delivery).where(
            Delivery.tracking_number == delivery_data.tracking_number
        )
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Tracking number already exists",
        )

    data = delivery_data.model_dump()

    employee_id = data.get("assigned_employee_id")

    if employee_id is not None:
        validate_employee_assignment(
            db,
            employee_id,
            data["city"],
        )
        data["status"] = "assigned"
    else:
        data["status"] = "pending"

    delivery = Delivery(**data)

    try:
        db.add(delivery)
        db.flush()

        record_delivery_event(
            db=db,
            delivery=delivery,
            event_type="created",
            description="Delivery created",
            new_status=delivery.status,
        )

        if employee_id is not None:
            employee = db.get(Employee, employee_id)

            record_delivery_event(
                db=db,
                delivery=delivery,
                event_type="assigned",
                description=f"Delivery assigned to {employee.name}",
                new_status=delivery.status,
                employee_id=employee.id,
                employee_name=employee.name,
            )

        db.commit()
        db.refresh(delivery)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not create delivery due to a data conflict",
        )

    return delivery


@router.get("", response_model=list[DeliveryResponse])
def list_deliveries(
    city: str | None = None,
    delivery_status: str | None = Query(
        default=None,
        alias="status",
    ),
    priority: str | None = None,
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    db: Session = Depends(get_db),
):
    statement = select(Delivery)

    if city:
        statement = statement.where(
            Delivery.city.ilike(city)
        )

    if delivery_status:
        statement = statement.where(
            Delivery.status == delivery_status
        )

    if priority:
        statement = statement.where(
            Delivery.priority == priority
        )

    statement = (
        statement
        .order_by(Delivery.id.desc())
        .offset(skip)
        .limit(limit)
    )

    return db.scalars(statement).all()

@router.get(
    "/risk-assessment",
    response_model=list[DeliveryRiskResponse],
)
def get_delivery_risk_assessment(
    db: Session = Depends(get_db),
):
    statement = (
        select(Delivery)
        .where(
            Delivery.status.notin_(["delivered", "cancelled"])
        )
        .order_by(Delivery.id.desc())
    )

    deliveries = db.scalars(statement).all()

    results = []

    for delivery in deliveries:
        assessment = assess_delivery_risk(delivery)

        results.append(
            {
                "delivery": delivery,
                **assessment,
            }
        )

    return results


@router.get("/{delivery_id}", response_model=DeliveryResponse)
def get_delivery(
    delivery_id: int,
    db: Session = Depends(get_db),
):
    delivery = db.get(Delivery, delivery_id)

    if delivery is None:
        raise HTTPException(
            status_code=404,
            detail="Delivery not found",
        )

    return delivery


@router.patch("/{delivery_id}", response_model=DeliveryResponse)
def update_delivery(
    delivery_id: int,
    delivery_data: DeliveryUpdate,
    db: Session = Depends(get_db),
):
    delivery = db.get(Delivery, delivery_id)

    if delivery is None:
        raise HTTPException(
            status_code=404,
            detail="Delivery not found",
        )

    if delivery.status in {"delivered", "cancelled"}:
        raise HTTPException(
            status_code=409,
            detail="Delivered or cancelled deliveries cannot be modified",
        )

    old_status = delivery.status
    old_employee_id = delivery.assigned_employee_id

    old_employee = (
        db.get(Employee, old_employee_id)
        if old_employee_id is not None
        else None
    )

    updates = delivery_data.model_dump(exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=400,
            detail="No fields provided for update",
        )

    new_employee_id = updates.get(
        "assigned_employee_id",
        delivery.assigned_employee_id,
    )

    if new_employee_id is not None:
        validate_employee_assignment(
            db,
            new_employee_id,
            delivery.city,
        )

    new_status = updates.get("status", delivery.status)

    allowed_transitions = {
        "pending": {"assigned", "cancelled"},
        "assigned": {"picked_up", "cancelled"},
        "picked_up": {"in_transit", "delayed", "failed", "cancelled"},
        "in_transit": {"delivered", "delayed", "failed", "cancelled"},
        "delayed": {"in_transit", "delivered", "failed", "cancelled"},
        "failed": {"assigned", "cancelled"},
    }

    if "status" in updates:
        allowed = allowed_transitions.get(delivery.status, set())

        if new_status not in allowed:
            raise HTTPException(
                status_code=409,
                detail=(
                    f"Invalid status transition: "
                    f"{delivery.status} -> {new_status}"
                ),
            )

    for field, value in updates.items():
        setattr(delivery, field, value)

    if "assigned_employee_id" in updates and "status" not in updates:
        if new_employee_id is not None and delivery.status == "pending":
            delivery.status = "assigned"
        elif new_employee_id is None and delivery.status == "assigned":
            delivery.status = "pending"

    if delivery.status == "delivered":
        delivery.delivered_at = datetime.now(timezone.utc)

    if delivery.assigned_employee_id != old_employee_id:
        if delivery.assigned_employee_id is not None:
            new_employee = db.get(
                Employee,
                delivery.assigned_employee_id,
            )

            record_delivery_event(
                db=db,
                delivery=delivery,
                event_type="assigned",
                description=f"Delivery assigned to {new_employee.name}",
                old_status=old_status,
                new_status=delivery.status,
                employee_id=new_employee.id,
                employee_name=new_employee.name,
            )
        else:
            record_delivery_event(
                db=db,
                delivery=delivery,
                event_type="unassigned",
                description="Delivery assignment removed",
                old_status=old_status,
                new_status=delivery.status,
                employee_id=old_employee_id,
                employee_name=old_employee.name if old_employee else None,
            )

    if delivery.status != old_status:
        event_type = (
            "cancelled"
            if delivery.status == "cancelled"
            else "status_changed"
        )

        record_delivery_event(
            db=db,
            delivery=delivery,
            event_type=event_type,
            description=f"Status changed from {old_status} to {delivery.status}",
            old_status=old_status,
            new_status=delivery.status,
        )

    try:
        db.commit()
        db.refresh(delivery)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Could not update delivery due to a data conflict",
        )

    return delivery


@router.delete("/{delivery_id}")
def cancel_delivery(
    delivery_id: int,
    db: Session = Depends(get_db),
):
    delivery = db.get(Delivery, delivery_id)

    if delivery is None:
        raise HTTPException(
            status_code=404,
            detail="Delivery not found",
        )

    if delivery.status in {"delivered", "cancelled"}:
        raise HTTPException(
            status_code=409,
            detail="Delivery is already completed or cancelled",
        )

    old_status = delivery.status
    delivery.status = "cancelled"

    record_delivery_event(
        db=db,
        delivery=delivery,
        event_type="cancelled",
        description="Delivery cancelled",
        old_status=old_status,
        new_status="cancelled",
        employee_id=delivery.assigned_employee_id,
    )

    db.commit()
    db.refresh(delivery)

    return {
        "message": "Delivery cancelled successfully",
        "delivery_id": delivery.id,
        "status": delivery.status,
    }

@router.get(
    "/{delivery_id}/history",
    response_model=list[DeliveryEventResponse],
)
def get_delivery_history(
    delivery_id: int,
    db: Session = Depends(get_db),
):
    delivery = db.get(Delivery, delivery_id)

    if delivery is None:
        raise HTTPException(
            status_code=404,
            detail="Delivery not found",
        )

    statement = (
        select(DeliveryEvent)
        .where(DeliveryEvent.delivery_id == delivery_id)
        .order_by(
            DeliveryEvent.created_at.asc(),
            DeliveryEvent.id.asc(),
        )
    )

    return db.scalars(statement).all()