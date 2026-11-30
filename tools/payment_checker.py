import json
from pathlib import Path
from collections import Counter


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "payments.json"
)


def check_payment(order_id: str) -> dict:
    """
    Check payment transactions associated with an order
    and identify possible duplicate successful payments.
    """

    if not order_id or not order_id.strip():
        return {
            "success": False,
            "error": "Order ID cannot be empty."
        }

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            payments = json.load(file)

        order_payments = [
            payment for payment in payments
            if payment["order_id"].lower() == order_id.strip().lower()
        ]

        if not order_payments:
            return {
                "success": True,
                "order_id": order_id,
                "transactions_found": 0,
                "transactions": [],
                "duplicate_payment_detected": False,
                "message": "No payment transactions found."
            }

        successful_payments = [
            payment for payment in order_payments
            if payment["payment_status"].lower() == "success"
        ]

        amount_counts = Counter(
            payment["amount"] for payment in successful_payments
        )

        duplicate_amounts = [
            amount for amount, count in amount_counts.items()
            if count > 1
        ]

        return {
            "success": True,
            "order_id": order_id,
            "transactions_found": len(order_payments),
            "successful_transactions": len(successful_payments),
            "duplicate_payment_detected": bool(duplicate_amounts),
            "duplicate_amounts": duplicate_amounts,
            "transactions": order_payments
        }

    except FileNotFoundError:
        return {
            "success": False,
            "error": "Payment data file is missing."
        }

    except (json.JSONDecodeError, KeyError, TypeError) as error:
        return {
            "success": False,
            "error": f"Invalid payment data: {error}"
        }

    except OSError as error:
        return {
            "success": False,
            "error": f"Unable to read payment data: {error}"
        }
