from unittest.mock import patch

from agent.agent import run_agent
from agent.tool_registry import execute_tool as real_execute_tool


def safe_execute_tool(tool_name, arguments):
    """
    Execute real investigation tools but simulate ticket creation
    to avoid generating duplicate tickets during testing.
    """

    if tool_name == "create_support_ticket":
        return {
            "success": True,
            "ticket": {
                "ticket_id": "TKT-TEST1234",
                "customer_id": arguments["customer_id"],
                "order_id": arguments["order_id"],
                "department": arguments["department"],
                "priority": arguments["priority"],
                "status": "open"
            }
        }

    return real_execute_tool(tool_name, arguments)


def test_agent():

    customer_request = (
        "Customer ID is CUST1001 and order ID is ORD1001. "
        "I ordered a laptop and my payment was deducted twice. "
        "Please investigate and help me resolve this."
    )

    # Mock only ticket creation; all investigation tools remain real.
    with patch(
        "agent.executor.execute_tool",
        side_effect=safe_execute_tool
    ):

        result = run_agent(customer_request)

    print("\n========== FINAL AGENT RESULT ==========")

    print("\nSuccess:", result["success"])

    print("\nInvestigation Results:")
    print(result.get("investigation_results"))

    print("\nExecution Trace:")
    print(result.get("execution_trace"))

    print("\nCustomer Response:")
    print(result.get("response", result.get("error")))

    # Verify agent execution
    assert result["success"] is True

    # Verify structured report
    report = result["report"]

    assert report["status"] == "completed"
    assert report["customer_request"] == customer_request

    # Verify required investigation tools
    required_tools = [
        "lookup_customer",
        "lookup_order",
        "check_payment",
        "search_knowledge_base"
    ]

    for tool_name in required_tools:
        assert tool_name in report["tools_used"]

    # Verify payment investigation
    payment_result = result["investigation_results"]["check_payment"]

    assert payment_result["duplicate_payment_detected"] is True
    assert payment_result["successful_transactions"] >= 2

    # Verify support ticket information
    assert report["support_ticket"] is not None
    assert report["support_ticket"]["ticket_id"] == "TKT-TEST1234"
    assert report["support_ticket"]["department"] == "Billing Team"

    # Verify execution trace
    assert len(report["execution_trace"]) >= 4

    # Verify final response exists
    assert report["final_response"]

    print("\nAll end-to-end agent assertions passed!")


if __name__ == "__main__":
    test_agent()
