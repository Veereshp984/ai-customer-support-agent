from tools.order_lookup import lookup_order


print("\nTest 1: Existing order")
print(lookup_order("ORD1001"))


print("\nTest 2: Unknown order")
print(lookup_order("ORD9999"))


print("\nTest 3: Empty order ID")
print(lookup_order(""))
