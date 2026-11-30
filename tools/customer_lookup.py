import json
from pathlib import Path


DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "customers.json"
)


def lookup_customer(customer_id: str) -> dict:
    """
    Retrieve customer details using customer ID.
    """

    if not customer_id or not customer_id.strip():
        return {
            "success": False,
            "error": "Customer ID cannot be empty."
        }

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            customers = json.load(file)

        for customer in customers:
            if customer["customer_id"].lower() == customer_id.strip().lower():
                return {
                    "success": True,
                    "customer": customer
                }

        return {
            "success": False,
            "error": f"Customer {customer_id} was not found."
        }

    except FileNotFoundError:
        return {
            "success": False,
            "error": "Customer data file is missing."
        }

    except (json.JSONDecodeError, KeyError) as error:
        return {
            "success": False,
            "error": f"Invalid customer data: {error}"
        }

    except OSError as error:
        return {
            "success": False,
            "error": f"Unable to read customer data: {error}"
        }
