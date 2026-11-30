import json

from models.report import SupportReport, ToolExecution


def test_support_report():

    print("\nTest 1: Create tool execution record")

    tool_execution = ToolExecution(
        iteration=1,
        tool="lookup_customer",
        arguments={
            "customer_id": "CUST1001"
        },
        success=True,
        result={
            "success": True,
            "customer": {
                "customer_id": "CUST1001"
            }
        }
    )

    print(tool_execution.model_dump())

    assert tool_execution.tool == "lookup_customer"
    assert tool_execution.success is True


    print("\nTest 2: Create complete support report")

    report = SupportReport(
        status="completed",
        customer_request="Investigate a possible duplicate payment.",
        goal="Investigate payment transactions and determine whether escalation is required.",
        investigation_summary=[
            "Customer lookup completed.",
            "Order lookup completed.",
            "Two successful transactions with matching amounts were found.",
            "Billing Team verification is required."
        ],
        tools_used=[
            "lookup_customer",
            "lookup_order",
            "check_payment",
            "search_knowledge_base",
            "create_support_ticket"
        ],
        execution_trace=[tool_execution],
        support_ticket={
            "ticket_id": "TKT-TEST1234",
            "department": "Billing Team",
            "priority": "high",
            "status": "open"
        },
        final_response=(
            "A possible duplicate payment was identified. "
            "The case has been escalated to the Billing Team for verification."
        )
    )

    print(report.model_dump())

    assert report.status == "completed"
    assert len(report.tools_used) == 5
    assert report.support_ticket["ticket_id"] == "TKT-TEST1234"


    print("\nTest 3: Convert report into JSON")

    report_json = report.model_dump_json(indent=4)

    print(report_json)

    # Verify that generated JSON is valid
    parsed_report = json.loads(report_json)

    assert parsed_report["status"] == "completed"
    assert parsed_report["tools_used"][0] == "lookup_customer"


    print("\nAll 3 report tests passed!")


if __name__ == "__main__":
    test_support_report()
