
from unittest.mock import patch

from agent.executor import execute_llm_tool_call


class MockFunction:
    def __init__(self, name, arguments):
        self.name = name
        self.arguments = arguments


class MockToolCall:
    def __init__(self, name, arguments):
        self.function = MockFunction(name, arguments)


def test_executor_recovery():

    empty_investigation = {}

    # Test 1: Unknown tool
    print("\nTest 1: Unknown tool")

    tool_call = MockToolCall(
        "unknown_tool",
        "{}"
    )

    result = execute_llm_tool_call(
        tool_call,
        empty_investigation
    )

    print(result)

    assert result["result"]["success"] is False
    assert "Unknown tool" in result["result"]["error"]


    # Test 2: Invalid JSON arguments
    print("\nTest 2: Invalid JSON arguments")

    tool_call = MockToolCall(
        "lookup_customer",
        "{invalid json"
    )

    result = execute_llm_tool_call(
        tool_call,
        empty_investigation
    )

    print(result)

    assert result["success"] is False
    assert "Invalid JSON arguments" in result["error"]


    # Test 3: Missing required arguments
    print("\nTest 3: Missing required arguments")

    tool_call = MockToolCall(
        "lookup_customer",
        "{}"
    )

    result = execute_llm_tool_call(
        tool_call,
        empty_investigation
    )

    print(result)

    assert result["result"]["success"] is False
    assert "Invalid tool arguments" in result["result"]["error"]


    # Test 4: Simulated tool execution failure
    print("\nTest 4: Simulated tool failure")

    tool_call = MockToolCall(
        "lookup_customer",
        '{"customer_id": "CUST1001"}'
    )

    with patch(
        "agent.executor.execute_tool",
        return_value={
            "success": False,
            "error": "Customer database temporarily unavailable."
        }
    ):

        result = execute_llm_tool_call(
            tool_call,
            empty_investigation
        )

    print(result)

    assert result["result"]["success"] is False
    assert "database temporarily unavailable" in result["result"]["error"]


    # Test 5: Ticket creation without investigation
    print("\nTest 5: Ticket creation without investigation")

    tool_call = MockToolCall(
        "create_support_ticket",
        """
        {
            "customer_id": "CUST1001",
            "order_id": "ORD1001",
            "issue": "Possible duplicate payment",
            "department": "Billing Team",
            "priority": "high",
            "investigation_summary": "Possible duplicate payment detected."
        }
        """
    )

    result = execute_llm_tool_call(
        tool_call,
        empty_investigation
    )

    print(result)

    assert result["success"] is False
    assert "Ticket creation blocked" in result["error"]


    print("\nAll 5 executor recovery tests passed!")


if __name__ == "__main__":
    test_executor_recovery()
