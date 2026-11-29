
from typing import Literal

from pydantic import BaseModel

from app.schemas.delivery import DeliveryResponse


class DeliveryRiskResponse(BaseModel):
    delivery: DeliveryResponse
    risk_score: int
    risk_level: Literal["low", "medium", "high"]
    risk_reasons: list[str]
    recommended_action: str
