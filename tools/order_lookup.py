import json
from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "orders.json"
)


def lookup_order(order_id: str) -> dict:
    """
    Retrieve order details using order ID.
    """

    if not order_id or not order_id.strip():
        return {
            "success": False,
            "error": "Order ID cannot be empty."
        }

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            orders = json.load(file)

        for order in orders:
            if order["order_id"].lower() == order_id.strip().lower():
                return {
                    "success": True,
                    "order": order
                }

        return {
            "success": False,
            "error": f"Order {order_id} was not found."
        }

    except FileNotFoundError:
        return {
            "success": False,
            "error": "Order data file is missing."
        }

    except (json.JSONDecodeError, KeyError) as error:
        return {
            "success": False,
            "error": f"Invalid order data: {error}"
        }

    except OSError as error:
        return {
            "success": False,
            "error": f"Unable to read order data: {error}"
        }
