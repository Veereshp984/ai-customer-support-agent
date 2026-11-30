import json
from pathlib import Path
from datetime import datetime
from uuid import uuid4


OUTPUT_DIR = (
    Path(__file__).resolve().parents[1] / "outputs"
)


def create_support_ticket(
    customer_id: str,
    order_id: str,
    issue: str,
    department: str,
    priority: str,
    investigation_summary: str
) -> dict:
    """
    Create and save a customer support escalation ticket.
    """

    required_fields = {
        "customer_id": customer_id,
        "order_id": order_id,
        "issue": issue,
        "department": department,
        "priority": priority,
        "investigation_summary": investigation_summary
    }

    for field, value in required_fields.items():
        if not isinstance(value, str) or not value.strip():
            return {
                "success": False,
                "error": f"{field} cannot be empty."
            }

    if priority.lower() not in {"low", "medium", "high"}:
        return {
            "success": False,
            "error": "Priority must be low, medium or high."
        }

    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        ticket = {
            "ticket_id": f"TKT-{uuid4().hex[:8].upper()}",
            "customer_id": customer_id,
            "order_id": order_id,
            "issue": issue,
            "department": department,
            "priority": priority.lower(),
            "investigation_summary": investigation_summary,
            "status": "open",
            "created_at": datetime.now().astimezone().isoformat()
        }

        output_file = OUTPUT_DIR / "support_tickets.json"

        existing_tickets = []

        if output_file.exists():
            with open(output_file, "r", encoding="utf-8") as file:
                existing_tickets = json.load(file)

            if not isinstance(existing_tickets, list):
                raise ValueError("Ticket data must contain a JSON list.")

        existing_tickets.append(ticket)

        with open(output_file, "w", encoding="utf-8") as file:
            json.dump(existing_tickets, file, indent=4)

        return {
            "success": True,
            "ticket": ticket
        }

    except (OSError, json.JSONDecodeError, ValueError) as error:
        return {
            "success": False,
            "error": f"Unable to create support ticket: {error}"
        }
