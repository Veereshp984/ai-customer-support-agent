# AI Customer Support Agent — Design Write-up

## 1. Design Decisions

The AI Customer Support Agent uses an LLM-driven architecture to investigate customer issues through multiple specialized tools. Rather than following a fixed execution sequence, the agent generates an investigation plan, selects relevant tools using function calling, evaluates their results, and decides whether further investigation is needed.

The system is built with Python and a Groq-hosted LLM. A centralized tool registry manages five tools: customer lookup, order lookup, payment checking, knowledge base search, and support ticket creation.

I chose this architecture to demonstrate dynamic planning and tool orchestration while keeping individual components modular and easy to maintain. The execution loop is bounded to prevent unlimited tool calls. Pydantic models provide structured report validation, while additional checks protect sensitive actions such as ticket creation.

## 2. Error Handling and Reliability

The agent handles invalid tool names, arguments, unexpected results, and tool execution failures. It prevents repeated identical failed calls and applies retry limits to ticket validation.

A deliberately induced customer lookup failure demonstrates how the agent detects a failure, avoids repeating the same unsuccessful operation, and reports the issue without creating an unsupported ticket.

Customer contact information is redacted from displayed results and final reports.

## 3. Limitations

The application currently uses synthetic customer, order, payment, and policy data stored in local JSON files. It does not connect to production databases, payment gateways, or external ticketing platforms.

Knowledge base retrieval uses keyword matching rather than semantic search. Payment analysis identifies possible duplicate transactions but cannot confirm fraud or guarantee a refund. Customer identity verification and actual refund processing are not implemented.

## 4. Future Improvements

With more development time, I would integrate PostgreSQL and real customer support APIs, implement semantic or hybrid retrieval for the knowledge base, and connect the ticket system to an external platform. I would also introduce secure identity verification, improve automated evaluation, and test the agent against a wider range of failure scenarios.

The project demonstrates how an LLM can combine planning, tool use, validation, and error handling to complete a multi-step customer support investigation.