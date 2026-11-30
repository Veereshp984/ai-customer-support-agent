from tools.ticket_generator import create_support_ticket


print("\nTest 1: Create valid ticket")

print(
    create_support_ticket(
        customer_id="CUST1001",
        order_id="ORD1001",
        issue="Duplicate payment",
        department="Billing Team",
        priority="high",
        investigation_summary=(
            "Two successful payments of Rs. 55000 "
            "were found for the same order."
        )
    )
)


print("\nTest 2: Missing customer ID")

print(
    create_support_ticket(
        customer_id="",
        order_id="ORD1001",
        issue="Duplicate payment",
        department="Billing Team",
        priority="high",
        investigation_summary="Duplicate payment detected."
    )
)


print("\nTest 3: Invalid priority")

print(
    create_support_ticket(
        customer_id="CUST1001",
        order_id="ORD1001",
        issue="Duplicate payment",
        department="Billing Team",
        priority="urgent",
        investigation_summary="Duplicate payment detected."
    )
)
