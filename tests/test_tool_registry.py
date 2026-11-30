
from agent.tool_registry import execute_tool


def test_tool_registry():

    # Test 1: Successful customer lookup
    print("\nTest 1: Customer lookup")

    result = execute_tool(
        "lookup_customer",
        {"customer_id": "CUST1001"}
    )

    print(result)
    assert result["success"] is True


    # Test 2: Successful order lookup
    print("\nTest 2: Order lookup")

    result = execute_tool(
        "lookup_order",
        {"order_id": "ORD1001"}
    )

    print(result)
    assert result["success"] is True


    # Test 3: Successful payment checker
    print("\nTest 3: Payment checker")

    result = execute_tool(
        "check_payment",
        {"order_id": "ORD1001"}
    )

    print(result)
    assert result["success"] is True


    # Test 4: Successful knowledge base search
    print("\nTest 4: Knowledge base")

    result = execute_tool(
        "search_knowledge_base",
        {"query": "duplicate payment refund"}
    )

    print(result)
    assert result["success"] is True


    # Test 5: Unknown tool
    print("\nTest 5: Unknown tool")

    result = execute_tool(
        "unknown_tool",
        {}
    )

    print(result)
    assert result["success"] is False
    assert "Unknown tool" in result["error"]


    # Test 6: Missing required argument
    print("\nTest 6: Invalid tool arguments")

    result = execute_tool(
        "lookup_customer",
        {}
    )

    print(result)
    assert result["success"] is False
    assert "Invalid tool arguments" in result["error"]


    # Test 7: Empty customer ID
    print("\nTest 7: Empty customer ID")

    result = execute_tool(
        "lookup_customer",
        {"customer_id": ""}
    )

    print(result)
    assert result["success"] is False


    print("\nAll 7 tool registry tests passed!")


if __name__ == "__main__":
    test_tool_registry()
