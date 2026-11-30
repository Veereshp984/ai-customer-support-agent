
from agent.executor import validate_ticket_creation


# Simulated successful investigation results
investigation_results = {
    "lookup_customer": {
        "success": True,
        "customer": {
            "customer_id": "CUST1001"
        }
    },
    "lookup_order": {
        "success": True,
        "order": {
            "order_id": "ORD1001",
            "customer_id": "CUST1001"
        }
    },
    "check_payment": {
        "success": True,
        "order_id": "ORD1001",
        "duplicate_payment_detected": True,
        "successful_transactions": 2
    },
    "search_knowledge_base": {
        "success": True,
        "results": [
            {
                "policy": {
                    "policy_id": "POL001",
                    "title": "Duplicate Payment Policy"
                },
                "relevance_score": 3
            }
        ]
    }
}


# Valid ticket details
valid_ticket = {
    "customer_id": "CUST1001",
    "order_id": "ORD1001",
    "investigation_summary": (
        "Possible duplicate payment detected. "
        "Billing Team verification is required."
    )
}


# Test 1: Valid ticket
print("\nTest 1: Valid ticket")

result = validate_ticket_creation(
    investigation_results,
    valid_ticket
)

print("Ticket allowed:", result)
assert result is True


# Test 2: Incorrect customer ID
print("\nTest 2: Incorrect customer ID")

invalid_customer_ticket = {
    **valid_ticket,
    "customer_id": "CUST9999"
}

result = validate_ticket_creation(
    investigation_results,
    invalid_customer_ticket
)

print("Ticket allowed:", result)
assert result is False


# Test 3: Confirmed duplicate claim
print("\nTest 3: Confirmed duplicate claim")

invalid_summary_ticket = {
    **valid_ticket,
    "investigation_summary": (
        "Confirmed duplicate payment. Refund required."
    )
}

result = validate_ticket_creation(
    investigation_results,
    invalid_summary_ticket
)

print("Ticket allowed:", result)
assert result is False


# Test 4: No duplicate payment detected
print("\nTest 4: No duplicate payment detected")

no_duplicate_results = {
    **investigation_results,
    "check_payment": {
        **investigation_results["check_payment"],
        "duplicate_payment_detected": False
    }
}

result = validate_ticket_creation(
    no_duplicate_results,
    valid_ticket
)

print("Ticket allowed:", result)
assert result is False


# Test 5: Payment order mismatch
print("\nTest 5: Payment order mismatch")

wrong_payment_results = {
    **investigation_results,
    "check_payment": {
        **investigation_results["check_payment"],
        "order_id": "ORD1002"
    }
}

result = validate_ticket_creation(
    wrong_payment_results,
    valid_ticket
)

print("Ticket allowed:", result)
assert result is False


# Test 6: Only one successful transaction
print("\nTest 6: Insufficient successful transactions")

insufficient_payment_results = {
    **investigation_results,
    "check_payment": {
        **investigation_results["check_payment"],
        "successful_transactions": 1
    }
}

result = validate_ticket_creation(
    insufficient_payment_results,
    valid_ticket
)

print("Ticket allowed:", result)
assert result is False


print("\nAll 6 ticket validation tests passed!")


if __name__ == "__main__":
    pass
