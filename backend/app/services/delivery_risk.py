
from datetime import datetime, timedelta, timezone

from app.models.delivery import Delivery


TERMINAL_STATUSES = {
    "delivered",
    "failed",
    "cancelled",
}


def assess_delivery_risk(
    delivery: Delivery,
    now: datetime | None = None,
) -> dict:
    now = now or datetime.now(timezone.utc)

    score = 0
    reasons = []

    if delivery.status in TERMINAL_STATUSES:
        return {
            "risk_score": 0,
            "risk_level": "low",
            "risk_reasons": [],
            "recommended_action": "No action required. Delivery is closed.",
        }

    scheduled = delivery.scheduled_delivery

    if scheduled is not None:
        if scheduled.tzinfo is None:
            scheduled = scheduled.replace(tzinfo=timezone.utc)

        if scheduled < now:
            score += 50
            reasons.append("Scheduled delivery time has passed.")
        elif scheduled <= now + timedelta(hours=24):
            score += 20
            reasons.append("Delivery is due within 24 hours.")

    if delivery.assigned_employee_id is None:
        score += 15
        reasons.append("No employee is assigned.")

    if delivery.priority == "high":
        score += 10
        reasons.append("Delivery has high priority.")
    elif delivery.priority == "urgent":
        score += 20
        reasons.append("Delivery has urgent priority.")

    if delivery.status == "delayed":
        score += 25
        reasons.append("Delivery is currently delayed.")


    score = min(score, 100)

    if score >= 60:
        risk_level = "high"
        action = "Escalate immediately and review the delivery."
    elif score >= 30:
        risk_level = "medium"
        action = "Monitor closely and take corrective action."
    else:
        risk_level = "low"
        action = "Continue normal delivery monitoring."

    if not reasons:
        reasons.append("No significant risk indicators detected.")

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "risk_reasons": reasons,
        "recommended_action": action,
    }
