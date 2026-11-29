from datetime import datetime

from pydantic import BaseModel, ConfigDict


class DeliveryEventResponse(BaseModel):
    id: int
    delivery_id: int
    event_type: str
    description: str
    old_status: str | None
    new_status: str | None
    employee_id: int | None
    employee_name: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
