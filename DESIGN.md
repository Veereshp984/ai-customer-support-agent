# AI Customer Support Agent — Design Document

## 1. Overview

The AI Customer Support Agent is an LLM-powered application that investigates customer issues using a set of specialized tools. Instead of following a fixed sequence of operations, the agent uses an LLM to understand the customer's request, create an investigation plan, select relevant tools, and generate a structured support response based on the collected evidence.

## 2. Architecture and Workflow

The system follows a modular agent architecture:

1. **Customer Input:** The customer describes an issue in natural language.
2. **Planning:** The Groq-hosted LLM analyzes the request and generates a structured investigation plan.
3. **Tool Selection:** The LLM selects appropriate tools based on the investigation requirements.
4. **Tool Execution:** The agent executes selected tools through a centralized tool registry.
5. **Result Evaluation:** Tool results are returned to the LLM, which can decide whether additional investigation is required.
6. **Final Response:** The agent generates a customer-facing response and a structured support report.

The execution loop is bounded to prevent unlimited tool calls.

## 3. Tools and Responsibilities

The agent has five specialized tools:

- **Customer Lookup:** Retrieves customer information from the local dataset.
- **Order Lookup:** Retrieves order details and checks the customer-order relationship.
- **Payment Checker:** Examines successful payment transactions and identifies possible duplicate-payment indicators.
- **Knowledge Base Search:** Searches support policies using keyword-based matching.
- **Ticket Generator:** Creates a local support ticket when the investigation satisfies the required validation conditions.

## 4. LLM Orchestration and Decision-Making

The Groq LLM is responsible for generating the investigation plan and selecting tools through function calling. The agent does not rely on a hardcoded sequence of tool executions.

Tool results are provided back to the LLM so it can determine the next action. The agent also applies execution limits, prevents repeated identical failed calls, and validates sensitive actions before allowing ticket creation.

## 5. Error Handling and Reliability

The system includes safeguards for unexpected tool results, invalid tool names, invalid arguments, tool execution failures, and ticket validation failures.

Ticket creation requires evidence from customer, order, payment, and policy investigations. If validation fails, the agent can reconsider its decision within defined retry limits. If an actual ticket-generation operation fails, the agent does not report that a ticket was created.

Sensitive customer information is redacted from displayed execution results and final responses.

## 6. Data and Technology

**Technology:** Python, Groq LLM API, Pydantic, JSON, python-dotenv.

**Data:** Synthetic customer, order, payment, and support-policy records stored in local JSON files.

The knowledge base currently uses keyword-based retrieval. Ticket records are stored locally in `outputs/support_tickets.json`.

## 7. Current Limitations and Future Improvements

The application uses synthetic data and does not connect to a production database, payment gateway, or external ticketing platform. Payment analysis identifies possible duplicate transactions but does not establish fraud or guarantee a refund. Identity verification and actual refund processing are not implemented.

Future improvements could include PostgreSQL integration, semantic or hybrid retrieval, external ticketing integration, and secure customer identity verification.

## 8. Conclusion

The project demonstrates an LLM-driven customer support workflow with dynamic planning, tool orchestration, evidence-based decisions, bounded execution, error recovery, and structured reporting.