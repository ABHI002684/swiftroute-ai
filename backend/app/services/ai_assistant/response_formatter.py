
from datetime import datetime


class LogisticsResponseFormatter:

    @staticmethod
    def format_report(context: dict) -> str:
        intent = context["intent"]

        if intent == "overview":
            return LogisticsResponseFormatter._format_overview(
                context.get("delivery_summary", {})
            )

        if intent == "risk":
            return LogisticsResponseFormatter._format_risks(
                context.get("high_risk_deliveries", [])
            )

        if intent == "employee":
            return LogisticsResponseFormatter._format_employees(
                context.get("employee_workload", [])
            )

        if intent == "city_detail":
            return LogisticsResponseFormatter._format_city_detail(
                context.get("city_summary", {})
            )

        if intent == "city":
            return LogisticsResponseFormatter._format_cities(
                context.get("city_statistics", [])
            )

        if intent == "filtered_deliveries":
            return LogisticsResponseFormatter._format_filtered_deliveries(
                context.get("filtered_deliveries", []),
                context,
            )

        if intent == "recent":
            return LogisticsResponseFormatter._format_recent(
                context.get("recent_deliveries", [])
            )

        return "I could not generate a report for this request."

    @staticmethod
    def _format_overview(data: dict) -> str:
        if not data:
            return "Delivery overview data is unavailable."

        lines = [
            "DELIVERY OPERATIONS OVERVIEW",
            f"Total deliveries: {data['total_deliveries']}",
            f"Active deliveries: {data['active_deliveries']}",
            f"Successfully delivered: {data['delivered']}",
            f"Failed deliveries: {data['failed']}",
            f"Cancelled deliveries: {data['cancelled']}",
            f"Overdue active deliveries: {data['overdue_deliveries']}",
            f"Active employees: {data['active_employees']}",
            f"Completion rate: {data['completion_rate']:.2f}%",
            "",
            "DELIVERY STATUS BREAKDOWN",
        ]

        for status, count in sorted(data["status_counts"].items()):
            lines.append(f"{status.replace('_', ' ').title()}: {count}")

        return "\n".join(lines)

    @staticmethod
    def _format_risks(deliveries: list[dict]) -> str:
        lines = [
            "DELIVERY RISK REPORT",
            f"Deliveries requiring attention: {len(deliveries)}",
        ]

        if not deliveries:
            lines.append(
                "No medium-risk or high-risk active deliveries were found."
            )
            return "\n".join(lines)

        for index, delivery in enumerate(deliveries, start=1):
            lines.extend([
                "",
                f"{index}. {delivery['tracking_number']}",
                f"City: {delivery['city']}",
                f"Status: {delivery['status']}",
                f"Priority: {delivery['priority']}",
                f"Risk score: {delivery['risk_score']}/100",
                f"Risk level: {delivery['risk_level']}",
                "Risk reasons:",
            ])

            lines.extend(
                f"- {reason}"
                for reason in delivery["risk_reasons"]
            )

            lines.append(
                f"Recommended action: {delivery['recommended_action']}"
            )

        return "\n".join(lines)


    @staticmethod
    def _format_employees(employees: list[dict]) -> str:
        if not employees:
            return "No employee workload records were found."

        lines = [
            "EMPLOYEE WORKLOAD REPORT",
            f"Employees returned: {len(employees)}",
            "Showing up to 20 employees, ordered by assigned deliveries.",
        ]

        for employee in employees:
            lines.extend([
                "",
                f"Employee: {employee['name']}",
                f"Employee code: {employee['employee_code']}",
                f"City: {employee['city']}",
                f"Active: {'Yes' if employee['is_active'] else 'No'}",
                f"Assigned deliveries: {employee['assigned_deliveries']}",
                f"Delivered: {employee['delivered']}",
                f"Completion rate: {employee['completion_rate']:.2f}%",
            ])

        return "\n".join(lines)

    @staticmethod
    def _format_city_detail(data: dict) -> str:
        if not data:
            return "City delivery data is unavailable."

        lines = [
            f"DELIVERY OVERVIEW: {data['city'].upper()}",
            f"Total deliveries: {data['total_deliveries']}",
            f"Active deliveries: {data['active_deliveries']}",
            f"Successfully delivered: {data['delivered']}",
            f"Failed deliveries: {data['failed']}",
            f"Cancelled deliveries: {data['cancelled']}",
            f"Overdue active deliveries: {data['overdue_deliveries']}",
            f"Completion rate: {data['completion_rate']:.2f}%",
            "",
            "DELIVERY STATUS BREAKDOWN",
        ]

        for status, count in sorted(data["status_counts"].items()):
            lines.append(
                f"{status.replace('_', ' ').title()}: {count}"
            )

        return "\n".join(lines)


    @staticmethod
    def _format_cities(cities: list[dict]) -> str:
        if not cities:
            return "No city performance records were found."

        lines = [
            "CITY DELIVERY PERFORMANCE",
            f"Cities covered: {len(cities)}",
        ]

        for city in cities:
            lines.extend([
                "",
                f"City: {city['city']}",
                f"Total deliveries: {city['total_deliveries']}",
                f"Delivered: {city['delivered']}",
                f"Completion rate: {city['completion_rate']:.2f}%",
            ])

        return "\n".join(lines)


    @staticmethod
    def _format_filtered_deliveries(
        deliveries: list[dict],
        context: dict,
    ) -> str:
        filters = []

        if context.get("city"):
            filters.append(f"City: {context['city']}")

        if context.get("status"):
            filters.append(f"Status: {context['status']}")

        if context.get("priority"):
            filters.append(f"Priority: {context['priority']}")

        lines = [
            "FILTERED DELIVERY REPORT",
            "Filters: " + (", ".join(filters) if filters else "None"),
            f"Matching deliveries: {len(deliveries)}",
        ]

        if not deliveries:
            lines.append("No matching active deliveries were found.")
            return "\n".join(lines)

        for index, delivery in enumerate(deliveries, start=1):
            lines.extend([
                "",
                f"{index}. {delivery['tracking_number']}",
                f"City: {delivery['city']}",
                f"Status: {delivery['status']}",
                f"Priority: {delivery['priority']}",
                f"Scheduled delivery: {delivery['scheduled_delivery'] or 'Not scheduled'}",
            ])

        return "\n".join(lines)

    @staticmethod
    def _format_recent(deliveries: list[dict]) -> str:
        lines = [
            "RECENT DELIVERY REPORT",
            f"Records returned: {len(deliveries)}",
        ]

        if not deliveries:
            lines.append("No recent deliveries were found.")
            return "\n".join(lines)

        lines.append(
            "These are the latest deliveries ordered by creation time."
        )

        for index, delivery in enumerate(deliveries, start=1):
            lines.extend([
                "",
                f"{index}. {delivery['tracking_number']}",
                f"City: {delivery['city']}",
                f"Status: {delivery['status']}",
                f"Priority: {delivery['priority']}",
                f"Created at: {delivery['created_at'] or 'Unavailable'}",
                f"Scheduled delivery: {delivery['scheduled_delivery'] or 'Not scheduled'}",
                f"Assigned employee: {delivery['assigned_employee'] or 'Unassigned'}",
            ])

        return "\n".join(lines)


logistics_response_formatter = LogisticsResponseFormatter()
