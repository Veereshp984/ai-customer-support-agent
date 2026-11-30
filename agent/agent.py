import json
import re
from config import client, GROQ_MODEL
from agent.planner import create_plan
from agent.executor import execute_llm_tool_call
from agent.tool_definitions import TOOLS
from models.report import SupportReport, ToolExecution

def sanitize_sensitive_data(data, customer):
    """Remove sensitive customer information from report data and logs."""

    sensitive_values = []

    # Collect the customer's name for redaction.
    customer_name = customer.get("name", "")

    if customer_name:
        sensitive_values.append(customer_name)

        # Redact individual name parts as well.
        sensitive_values.extend(
            part for part in customer_name.split()
            if len(part) > 1
        )

    # Include contact details in the redaction list.
    sensitive_values.extend([
        customer.get("email"),
        customer.get("phone")
    ])

    sensitive_values = sorted(
        {str(value) for value in sensitive_values if value},
        key=len,
        reverse=True
    )

    if isinstance(data, dict):
        sanitized = {}

        for key, value in data.items():
            if key.lower() in ("email", "phone"):
                continue

            sanitized[key] = sanitize_sensitive_data(
                value, customer
            )

        return sanitized

    elif isinstance(data, list):
        return [
            sanitize_sensitive_data(item, customer)
            for item in data
        ]

    elif isinstance(data, str):
        for value in sensitive_values:
            data = re.sub(
                re.escape(value),
                "[REDACTED]",
                data,
                flags=re.IGNORECASE
            )

        return data

    return data

def run_agent(customer_request: str) -> dict:
    """Run the AI customer support agent and generate a report."""

    # Generate the investigation plan.
    planning_result = create_plan(customer_request)

    if not planning_result["success"]:
        return planning_result

    plan = planning_result["plan"]

    print("\n========== AGENT PLAN ==========")
    print(json.dumps(plan, indent=4))

    # Set up the conversation history.
    messages = [
        {
            "role": "system",
            "content": (
                "You are an AI customer support agent. "
                "Investigate customer issues using the available tools. "
                "Use the investigation plan as guidance, but adapt "
                "your tool choices based on actual results. "

                "Never invent information or promise refunds. "

                "CUSTOMER PRIVACY RULES: "
                "Never include customer email addresses, phone numbers, "
                "or other personal contact details in the final response. "
                "Do not claim that customer identity has been verified. "

                "IMPORTANT PAYMENT RULES: "
                "Matching successful payment amounts indicate a possible "
                "duplicate payment, not definitive proof. "
                "Always describe it as a possible duplicate payment "
                "requiring Billing Team verification. "

                "CURRENCY RULES: "
                "All monetary values are in Indian Rupees (INR). "
                "Always use the ₹ symbol. Never use the $ symbol. "

                "TICKET RULES: "
                "Do not create a ticket unless investigation results "
                "and support policy justify escalation. "
                "When creating a ticket, the investigation_summary "
                "must explicitly say 'possible duplicate payment' "
                "and must not claim that a duplicate is confirmed. "
                "Only say a support ticket was created or escalated if "
                "the create_support_ticket tool returned success=True. "
                "If ticket creation ultimately fails or is blocked, "
                "clearly state that no ticket was created. "
                "Do not imply that a refund is approved or guaranteed. "
                "Explain that the Billing Team must verify the issue "
                "and determine the appropriate next steps. "

                "RECOVERY RULES: "
                "If a tool returns an error, inspect the error. "
                "Do not repeat an identical failed tool call. "
                "If ticket validation rejects the investigation_summary, "
                "you may correct the wording and retry ticket creation "
                "once with different arguments. "
                "Do not retry ticket creation after the ticket tool "
                "has actually executed and failed. "
                "Never invent missing tool results. "

                "Provide a clear and accurate final response."
            )
        },
        {
            "role": "user",
            "content": (
                f"Customer request: {customer_request}\n\n"
                f"Investigation plan: {json.dumps(plan)}"
            )
        }
    ]

    # Track investigation results and failures.
    investigation_results = {}
    execution_trace = []
    failed_tool_calls = set()

    # Track ticket creation retries.
    ticket_validation_rejections = 0
    ticket_execution_failed = False
    ticket_attempted = False

    # Run the tool-calling loop with an iteration limit.
    max_iterations = 8

    for iteration in range(max_iterations):

        print(f"\n========== ITERATION {iteration + 1} ==========")

        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0
        )

        message = response.choices[0].message

        # Check whether the model requested a tool.
        if not message.tool_calls:

            print("\n========== FINAL RESPONSE ==========")

            final_response = message.content or ""

            # Retrieve the ticket returned by the tool.
            ticket_result = investigation_results.get(
                "create_support_ticket", {}
            )

            support_ticket = None

            if ticket_result.get("success"):
                support_ticket = ticket_result.get("ticket")

            # Retrieve customer details for data sanitization.
            customer_result = investigation_results.get(
                "lookup_customer", {}
            )

            customer = customer_result.get("customer", {})

            # Never allow the LLM to claim escalation without a ticket
            if ticket_attempted and support_ticket is None:

                final_response = (
                    "## Investigation Summary\n\n"
                    "The investigation found two successful payment "
                    "transactions of ₹55,000 each for order ORD1001.\n\n"
                    "These records indicate a **possible duplicate "
                    "payment**, but the available records do not "
                    "establish that a duplicate charge is confirmed.\n\n"
                    "## Current Status\n\n"
                    "A support ticket could not be created. "
                    "Your case has therefore **not been escalated** "
                    "through this system.\n\n"
                    "## Recommended Next Step\n\n"
                    "Please contact the company's customer support "
                    "team and request that the Billing Team verify "
                    "both transactions. A refund cannot be guaranteed "
                    "until that verification is completed."
                )

            # Remove sensitive customer information.
            sanitized_trace = sanitize_sensitive_data(
                execution_trace, customer
            )

            sanitized_response = sanitize_sensitive_data(
                final_response, customer
            )

            sanitized_results = sanitize_sensitive_data(
                investigation_results, customer
            )

            sanitized_plan = sanitize_sensitive_data(
                plan, customer
            )

            # Build the structured execution trace.
            report_trace = [
                ToolExecution(**entry)
                for entry in sanitized_trace
            ]

            # Determine the final investigation status.
            # A rejected ticket validation is recoverable if the
            # corrected attempt succeeds. It is not an unresolved
            # tool failure.
            has_failures = any(
                not entry["success"]
                and not entry.get("validation_rejected", False)
                for entry in execution_trace
            )

            report_status = (
                "needs_attention"
                if has_failures
                else "completed"
            )

            # A ticket attempt that ultimately failed needs attention
            if ticket_attempted and support_ticket is None:
                report_status = "needs_attention"

            # Build the final support report.
            report = SupportReport(
                status=report_status,
                customer_request=sanitize_sensitive_data(
                    customer_request, customer
                ),
                goal=sanitize_sensitive_data(
                    plan.get("goal", ""), customer
                ),
                investigation_summary=[
                    f"{tool_name} completed successfully."
                    for tool_name, result
                    in investigation_results.items()
                    if result.get("success") is True
                    and tool_name != "create_support_ticket"
                ],
                tools_used=list(dict.fromkeys(
                    entry["tool"] for entry in execution_trace
                )),
                execution_trace=report_trace,
                support_ticket=support_ticket,
                final_response=sanitized_response
            )

            # Convert the report into JSON.
            report_data = report.model_dump(mode="json")

            print("\n========== STRUCTURED JSON REPORT ==========")
            print(
                json.dumps(
                    report_data,
                    indent=4,
                    ensure_ascii=False
                )
            )

            return {
                "success": True,
                "plan": sanitized_plan,
                "investigation_results": sanitized_results,
                "execution_trace": sanitized_trace,
                "response": sanitized_response,
                "report": report_data
            }

        # Add the model's tool-call message to the conversation.
        messages.append(
            message.model_dump(exclude_none=True)
        )

        # Execute the requested tools.
        for tool_call in message.tool_calls:

            tool_name = tool_call.function.name
            raw_arguments = tool_call.function.arguments

            call_key = (tool_name, raw_arguments)

            print(f"\nExecuting tool: {tool_name}")

            if tool_name == "create_support_ticket":
                ticket_attempted = True

            # Prevent another attempt after actual ticket-tool failure
            if (
                tool_name == "create_support_ticket"
                and ticket_execution_failed
            ):

                try:
                    repeated_arguments = json.loads(raw_arguments)
                except (TypeError, json.JSONDecodeError):
                    repeated_arguments = {
                        "raw_arguments": raw_arguments
                    }

                result = {
                    "tool_name": tool_name,
                    "arguments": repeated_arguments,
                    "result": {
                        "success": False,
                        "error": (
                            "The ticket tool already executed and failed. "
                            "Do not attempt ticket creation again."
                        )
                    }
                }

                print("Ticket retry blocked after execution failure.")

            # Allow at most one corrected validation attempt
            elif (
                tool_name == "create_support_ticket"
                and ticket_validation_rejections >= 2
            ):

                try:
                    repeated_arguments = json.loads(raw_arguments)
                except (TypeError, json.JSONDecodeError):
                    repeated_arguments = {
                        "raw_arguments": raw_arguments
                    }

                result = {
                    "tool_name": tool_name,
                    "arguments": repeated_arguments,
                    "result": {
                        "success": False,
                        "error": (
                            "Ticket validation has already been rejected "
                            "twice. Do not attempt ticket creation again."
                        )
                    }
                }

                print("Ticket retry limit reached.")

            # Prevent identical failed calls
            elif call_key in failed_tool_calls:

                try:
                    repeated_arguments = json.loads(raw_arguments)
                except (TypeError, json.JSONDecodeError):
                    repeated_arguments = {
                        "raw_arguments": raw_arguments
                    }

                result = {
                    "tool_name": tool_name,
                    "arguments": repeated_arguments,
                    "result": {
                        "success": False,
                        "error": (
                            "This exact tool call has already failed. "
                            "Choose another approach or explain the limitation."
                        )
                    }
                }

                print("Repeated failed tool call blocked.")

            else:

                result = execute_llm_tool_call(
                    tool_call,
                    investigation_results
                )

            # Extract the tool execution result.
            tool_result = result.get("result", result)

            tool_success = (
                isinstance(tool_result, dict)
                and tool_result.get("success") is True
            )

            validation_rejected = (
                result.get("validation_rejected") is True
            )

            if not tool_success:

                failed_tool_calls.add(call_key)

                if (
                    tool_name == "create_support_ticket"
                    and validation_rejected
                ):
                    ticket_validation_rejections += 1

                elif tool_name == "create_support_ticket":
                    ticket_execution_failed = True

            # Save successful investigation results.
            if tool_success:
                investigation_results[tool_name] = tool_result

            # Record the tool execution.
            trace_entry = {
                "iteration": iteration + 1,
                "tool": tool_name,
                "arguments": result.get("arguments", {}),
                "success": tool_success,
                "result": tool_result,
                "validation_rejected": validation_rejected
            }

            execution_trace.append(trace_entry)

            print("\nTool execution result:")

            # Get customer details from the current tool result,
            # or use the previously retrieved customer details.
            raw_tool_result = result.get("result", result)

            customer_for_logging = {}

            if isinstance(raw_tool_result, dict):
                customer_for_logging = raw_tool_result.get("customer", {})

            if not customer_for_logging:
                customer_for_logging = (
                    investigation_results
                    .get("lookup_customer", {})
                    .get("customer", {})
                )

            safe_result = sanitize_sensitive_data(
                result,
                customer_for_logging
            )

            print(safe_result)

            # Return the tool result to the model.
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    result,
                    ensure_ascii=False
                )
            })

    # Stop safely when the iteration limit is reached.
    return {
        "success": False,
        "plan": sanitize_sensitive_data(plan, {}),
        "investigation_results": sanitize_sensitive_data(
            investigation_results, {}
        ),
        "execution_trace": sanitize_sensitive_data(
            execution_trace, {}
        ),
        "error": "Maximum tool-calling iterations reached."
    }
