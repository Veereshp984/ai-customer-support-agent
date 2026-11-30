from tools.payment_checker import check_payment


print("\nTest 1: Duplicate payment")
print(check_payment("ORD1001"))


print("\nTest 2: Single successful payment")
print(check_payment("ORD1002"))


print("\nTest 3: Order with no payment records")
print(check_payment("ORD9999"))


print("\nTest 4: Empty order ID")
print(check_payment(""))
