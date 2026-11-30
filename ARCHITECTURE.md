
# AI Customer Support Agent - Architecture

## System Architecture Diagram

```mermaid
flowchart TD
    A["Customer Request"] --> B["main.py"]
    B --> C["AI Agent"]
    C --> D["LLM Planner"]
    D <--> E["Groq LLM"]
    D --> F["Execution Plan"]
    F --> C

    C --> G["LLM Tool-Calling Loop"]
    G <--> E
    G --> H["Tool Executor"]
    H --> I["Tool Registry"]

    I --> J["Customer Lookup"]
    I --> K["Order Lookup"]
    I --> L["Payment Checker"]
    I --> M["Knowledge Base Search"]
    I --> N["Ticket Generator"]

    J --> O[("JSON Data Files")]
    K --> O
    L --> O
    M --> O
    N --> P[("support_tickets.json")]

    H --> G
    G --> Q["Privacy Sanitization"]
    Q --> R["Structured Support Report"]
    R --> S["Customer Response"]
```

## Architecture Explanation

1. **Customer Request:** Accepts the customer's issue through the CLI.
2. **AI Agent:** Coordinates planning, tool execution, and response generation.
3. **LLM Planner:** Uses Groq to convert the request into an investigation plan.
4. **Tool-Calling Loop:** Allows the LLM to select tools dynamically based on previous results.
5. **Tool Executor:** Validates and executes requested tool calls.
6. **Tool Registry:** Maps tool names to their implementations.
7. **Tools:** Retrieve customer, order, payment, and policy information or create support tickets.
8. **Recovery Mechanism:** Handles tool errors and prevents repeated failed calls.
9. **Privacy Sanitization:** Removes sensitive customer information from reports and logs.
10. **Support Report:** Produces structured JSON and a customer-facing response.

## Data Storage

- Customer, order, payment, and policy records are stored in local JSON files.
- Support tickets are stored in `outputs/support_tickets.json`.
- Execution logs are stored in the `logs/` directory.

## Important Implementation Note

The knowledge base currently uses keyword-based JSON policy search. It does not use embedding-based vector retrieval.
