
from typing import Literal

from pydantic import BaseModel


class AnalyticsOverview(BaseModel):
    total_deliveries: int
    delivered: int
    failed: int
    cancelled: int
    completion_rate: float
    active_employees: int


class StatusDistribution(BaseModel):
    status: str
    count: int


class CityPerformance(BaseModel):
    city: str
    total_deliveries: int
    delivered: int
    completion_rate: float


class EmployeePerformance(BaseModel):
    employee_id: int
    employee_code: str
    name: str
    city: str
    assigned_deliveries: int
    delivered: int
    completion_rate: float


class DeliveryTrend(BaseModel):
    period: str
    created: int
    delivered: int


class AnalyticsResponse(BaseModel):
    period: Literal["7d", "30d", "90d", "all"]
    overview: AnalyticsOverview
    status_distribution: list[StatusDistribution]
    city_performance: list[CityPerformance]
    employee_performance: list[EmployeePerformance]
    delivery_trends: list[DeliveryTrend]
