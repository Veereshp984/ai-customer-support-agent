from tools.knowledge_base import search_knowledge_base


print("\nTest 1: Duplicate payment policy")
print(
    search_knowledge_base(
        "customer charged twice duplicate payment"
    )
)


print("\nTest 2: Delivery policy")
print(
    search_knowledge_base(
        "order delivery delayed shipment"
    )
)


print("\nTest 3: Empty query")
print(search_knowledge_base(""))


print("\nTest 4: Unrelated query")
print(
    search_knowledge_base(
        "weather forecast cricket"
    )
)
