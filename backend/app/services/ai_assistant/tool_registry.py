
import json

from sqlalchemy.orm import Session

from app.services.ai_assistant.data_retrieval import (
    logistics_data_retriever,
)


TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_delivery_overview",
            "description": "Get overall delivery counts, status distribution, completion rate, active employees and overdue deliveries.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_statistics",
            "description": "Get delivery totals and completion rates grouped by city.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_delayed_deliveries_by_city",
            "description": "Get the exact number of delayed deliveries grouped by city, ordered from highest to lowest.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_employee_workload",
            "description": "Get employee workload. Optionally filter by city and return only employees with assigned deliveries.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": ["string", "null"],
                        "description": "City to filter employees by.",
                    },
                    "only_assigned": {
                        "type": "boolean",
                        "description": "Only return employees with assigned deliveries.",
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Maximum number of employees, between 1 and 50.",
                    },
                },
                "required": ["city", "only_assigned", "limit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_delivery_risk_analysis",
            "description": "Get deliveries with medium or high operational risk. Terminal deliveries are excluded.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": ["string", "null"]},
                    "priority": {"type": ["string", "null"]},
                    "status": {"type": ["string", "null"]},
                    "limit": {"type": "integer"},
                },
                "required": ["city", "priority", "status", "limit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_filtered_deliveries",
            "description": "Get delivery records filtered by city, status and priority. Defaults to active deliveries.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": ["string", "null"]},
                    "status": {"type": ["string", "null"]},
                    "priority": {"type": ["string", "null"]},
                    "limit": {"type": "integer"},
                },
                "required": ["city", "status", "priority", "limit"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_recent_deliveries",
            "description": "Get the most recently created delivery records.",
            "parameters": {
                "type": "object",
                "properties": {
                    "limit": {"type": "integer"},
                },
                "required": ["limit"],
            },
        },
    },
]


class ToolRegistry:
    def __init__(self):
        self.tools = {
            "get_delivery_overview": self._get_delivery_overview,
            "get_city_statistics": self._get_city_statistics,
            "get_delayed_deliveries_by_city": self._get_delayed_deliveries_by_city,
            "get_employee_workload": self._get_employee_workload,
            "get_delivery_risk_analysis": self._get_delivery_risk_analysis,
            "get_filtered_deliveries": self._get_filtered_deliveries,
            "get_recent_deliveries": self._get_recent_deliveries,
        }

    @staticmethod
    def get_definitions() -> list[dict]:
        return TOOL_DEFINITIONS

    def execute(
        self,
        db: Session,
        name: str,
        arguments: dict,
    ) -> str:
        if name not in self.tools:
            raise ValueError(f"Unknown tool: {name}")

        if not isinstance(arguments, dict):
            raise ValueError("Tool arguments must be an object.")

        result = self.tools[name](db, arguments)
        return json.dumps(result, default=str)

    @staticmethod
    def _validate_arguments(
        arguments: dict,
        allowed: set[str],
    ) -> None:
        unexpected = set(arguments) - allowed
        if unexpected:
            raise ValueError(
                f"Unexpected tool arguments: {sorted(unexpected)}"
            )

    @staticmethod
    def _optional_string(value, field: str) -> str | None:
        if value is None:
            return None
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field} must be a non-empty string or null.")
        return value.strip()

    @staticmethod
    def _limit(value, default: int = 10) -> int:
        if value is None:
            value = default
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("limit must be an integer.")
        return max(1, min(value, 50))

    def _get_delivery_overview(self, db, args):
        self._validate_arguments(args, set())
        return logistics_data_retriever.get_delivery_summary(db)

    def _get_city_statistics(self, db, args):
        self._validate_arguments(args, set())
        return logistics_data_retriever.get_city_statistics(db)

    def _get_delayed_deliveries_by_city(self, db, args):
        self._validate_arguments(args, set())
        return logistics_data_retriever.get_delayed_deliveries_by_city(db)

    def _get_employee_workload(self, db, args):
        self._validate_arguments(
            args,
            {"city", "only_assigned", "limit"},
        )

        only_assigned = args.get("only_assigned", True)
        if not isinstance(only_assigned, bool):
            raise ValueError("only_assigned must be a boolean.")

        return logistics_data_retriever.get_employee_workload(
            db,
            city=self._optional_string(args.get("city"), "city"),
            only_assigned=only_assigned,
            limit=self._limit(args.get("limit"), 20),
        )

    def _get_delivery_risk_analysis(self, db, args):
        self._validate_arguments(
            args,
            {"city", "priority", "status", "limit"},
        )

        return logistics_data_retriever.get_high_risk_deliveries(
            db,
            city=self._optional_string(args.get("city"), "city"),
            priority=self._optional_string(args.get("priority"), "priority"),
            status=self._optional_string(args.get("status"), "status"),
            limit=self._limit(args.get("limit"), 10),
        )

    def _get_filtered_deliveries(self, db, args):
        self._validate_arguments(
            args,
            {"city", "status", "priority", "limit"},
        )

        return logistics_data_retriever.get_filtered_deliveries(
            db,
            city=self._optional_string(args.get("city"), "city"),
            status=self._optional_string(args.get("status"), "status"),
            priority=self._optional_string(args.get("priority"), "priority"),
            limit=self._limit(args.get("limit"), 20),
        )

    def _get_recent_deliveries(self, db, args):
        self._validate_arguments(args, {"limit"})

        return logistics_data_retriever.get_recent_deliveries(
            db,
            limit=self._limit(args.get("limit"), 10),
        )


tool_registry = ToolRegistry()
