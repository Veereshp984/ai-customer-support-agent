import json

from agent.tool_registry import execute_tool


def get_ticket_validation_error(
    investigation_results: dict,
    ticket_arguments: dict
) -> str | None:
    """
    Validate investigation evidence before allowing ticket creation.
    """

    required_tools = [
        "lookup_customer",
        "lookup_order",
        "check_payment",
        "search_knowledge_base"
    ]

    # 1. Verify all required investigations succeeded
    for tool_name in required_tools:
        result = investigation_results.get(tool_name)

        if not isinstance(result, dict) or not result.get("success"):
            return f"Required investigation failed: {tool_name}"

    customer_result = investigation_results["lookup_customer"]
    order_result = investigation_results["lookup_order"]
    payment_result = investigation_results["check_payment"]
    policy_result = investigation_results["search_knowledge_base"]

    # 2. Validate customer ID
    customer = customer_result.get("customer", {})

    if customer.get("customer_id") != ticket_arguments.get("customer_id"):
        return "Customer ID does not match the investigated customer."

    # 3. Validate order ID
    order = order_result.get("order", {})

    if order.get("order_id") != ticket_arguments.get("order_id"):
        return "Order ID does not match the investigated order."

    # 4. Verify order ownership
    if order.get("customer_id") != ticket_arguments.get("customer_id"):
        return "The investigated order does not belong to this customer."

    # 5. Verify payment investigation belongs to the order
    if payment_result.get("order_id") != ticket_arguments.get("order_id"):
        return "Payment investigation does not match the requested order."

    # 6. Verify possible duplicate payment evidence
    if not payment_result.get("duplicate_payment_detected"):
        return "No possible duplicate payment was detected."

    # 7. Verify at least two successful transactions
    if payment_result.get("successful_transactions", 0) < 2:
        return "Insufficient successful transactions for escalation."

    # 8. Verify duplicate payment policy
    policies = policy_result.get("results", [])

    has_duplicate_policy = any(
        item.get("policy", {}).get("policy_id") == "POL001"
        for item in policies
        if isinstance(item, dict)
    )

    if not has_duplicate_policy:
        return "Duplicate Payment Policy (POL001) was not retrieved."

    # 9. Validate investigation summary
    summary = ticket_arguments.get("investigation_summary", "")

    if not isinstance(summary, str) or not summary.strip():
        return "Investigation summary is missing."

    summary_lower = summary.lower()

    forbidden_phrases = [
        "confirmed duplicate",
        "duplicate payment confirmed",
        "proven duplicate",
        "definitely duplicated"
    ]

    if any(phrase in summary_lower for phrase in forbidden_phrases):
        return "Investigation summary incorrectly claims a confirmed duplicate."

    # Require the summary to describe the finding cautiously.
    # Accept equivalent wording instead of relying on one exact phrase.
    cautious_terms = [
        "possible",
        "potential",
        "suspected",
        "appears to be",
        "may be"
    ]

    if not any(term in summary_lower for term in cautious_terms):
        return "Investigation summary must describe the duplicate as unconfirmed."

    return None


def validate_ticket_creation(
    investigation_results: dict,
    ticket_arguments: dict
) -> bool:
    """
    Return True only when all ticket validation checks pass.
    """

    return (
        get_ticket_validation_error(
            investigation_results,
            ticket_arguments
        ) is None
    )


def execute_llm_tool_call(
    tool_call,
    investigation_results: dict
) -> dict:
    """
    Execute a tool requested by the LLM.
    """

    try:
        tool_name = tool_call.function.name
        raw_arguments = tool_call.function.arguments

        arguments = json.loads(raw_arguments)

        if not isinstance(arguments, dict):
            return {
                "success": False,
                "error": "Tool arguments must be a JSON object."
            }

        # Validate ticket creation before execution
        if tool_name == "create_support_ticket":

            validation_error = get_ticket_validation_error(
                investigation_results,
                arguments
            )

            if validation_error:
                error_message = (
                    "Ticket creation blocked. "
                    f"Reason: {validation_error}"
                )

                return {
                    "success": False,
                    "validation_rejected": True,
                    "tool_name": tool_name,
                    "arguments": arguments,
                    "error": error_message,
                    "result": {
                        "success": False,
                        "error": error_message
                    }
                }

        # Execute requested tool
        result = execute_tool(tool_name, arguments)

        return {
            "tool_name": tool_name,
            "arguments": arguments,
            "result": result
        }

    except json.JSONDecodeError as error:
        return {
            "success": False,
            "error": f"Invalid JSON arguments: {error}"
        }

    except Exception as error:
        return {
            "success": False,
            "error": f"Tool execution error: {error}"
        }
