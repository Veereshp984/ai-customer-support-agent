TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_customer",
            "description": "Find a customer using their customer ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "The customer's ID."
                    }
                },
                "required": ["customer_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "lookup_order",
            "description": "Find order details using an order ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID."
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_payment",
            "description": (
                    "Check successful payment transactions for an order. "
                    "Identify possible duplicate payments based on matching amounts. "
                    "This is an indicator for further verification, not proof "
                    "of a confirmed duplicate charge."
                ),
            "parameters": {
                "type": "object",
                "properties": {
                    "order_id": {
                        "type": "string",
                        "description": "The order ID."
                    }
                },
                "required": ["order_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search support policies for relevant information about a customer issue.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Keywords describing the customer's issue."
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "create_support_ticket",
            "description": (
                "Create a customer support escalation ticket "
                "after the investigation and policy checks "
                "justify escalation."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "customer_id": {
                        "type": "string",
                        "description": "Customer ID."
                    },
                    "order_id": {
                        "type": "string",
                        "description": "Order ID."
                    },
                    "issue": {
                        "type": "string",
                        "description": "Description of the customer issue."
                    },
                    "department": {
                        "type": "string",
                        "description": "Department responsible for handling the issue."
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["low", "medium", "high"],
                        "description": "Ticket priority."
                    },
                    "investigation_summary": {
                        "type": "string",
                        "description": "Summary of investigation findings."
                    }
                },
                "required": [
                    "customer_id",
                    "order_id",
                    "issue",
                    "department",
                    "priority",
                    "investigation_summary"
                ]
            }
        }
    }
]
