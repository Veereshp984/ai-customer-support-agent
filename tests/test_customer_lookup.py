from tools.customer_lookup import lookup_customer


# Test 1: Existing customer
print("\nTest 1: Existing customer")
print(lookup_customer("CUST1001"))


# Test 2: Non-existing customer
print("\nTest 2: Unknown customer")
print(lookup_customer("CUST9999"))


# Test 3: Empty customer ID
print("\nTest 3: Empty customer ID")
print(lookup_customer(""))
