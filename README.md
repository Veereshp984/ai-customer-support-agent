# AI-Powered Customer Support Agent 🤖

An LLM-powered customer support agent that investigates customer issues using dynamic planning, tool calling, and automated tool orchestration.

Instead of following a fixed sequence of operations, the agent understands a customer's request, creates an investigation plan, selects relevant tools dynamically, analyzes the results, and generates a structured support report with a customer-facing response.

## 🚀 Key Features

- **LLM-Driven Planning:** Uses Groq LLM to understand customer requests and generate investigation plans.
- **Dynamic Tool Calling:** Selects tools based on the current investigation and previous tool results.
- **Customer Lookup:** Retrieves customer information from local JSON records.
- **Order Lookup:** Checks order details, product information, and delivery status.
- **Payment Investigation:** Identifies multiple successful transactions and flags possible duplicate payments.
- **Knowledge Base Search:** Searches support policies using keyword-based matching.
- **Automated Ticket Creation:** Creates local support tickets when investigation evidence and policy justify escalation.
- **Error Recovery:** Detects tool failures and prevents repeated identical failed calls.
- **Privacy Protection:** Redacts sensitive customer information from reports and terminal logs.
- **Structured Reporting:** Generates a structured JSON support report and a customer-facing response.
- **Streamlit Dashboard:** Provides a web interface to submit requests, inspect investigation results, and download reports.

## 🏗️ Architecture

The system follows an LLM-driven agent architecture.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the system architecture diagram and detailed explanation.

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| Groq API | LLM-powered planning and tool selection |
| Streamlit | Web dashboard |
| JSON | Synthetic customer, order, payment, and policy data |
| Pydantic | Structured report models and validation |
| python-dotenv | Environment variable management |
| pytest | Automated testing |

## 📁 Project Structure

```text
customer-support-agent/
│
├── agent/
│   ├── agent.py
│   ├── planner.py
│   ├── executor.py
│   ├── tool_definitions.py
│   └── tool_registry.py
│
├── tools/
│   ├── customer_lookup.py
│   ├── order_lookup.py
│   ├── payment_checker.py
│   ├── knowledge_base.py
│   └── ticket_generator.py
│
├── data/
│   ├── customers.json
│   ├── orders.json
│   ├── payments.json
│   └── support_policies.json
│
├── models/
│   ├── schemas.py
│   └── report.py
│
├── outputs/
│   └── support_tickets.json
│
├── logs/
│   ├── 01_successful_investigation.log
│   └── 02_tool_failure_recovery.log
│
├── tests/
│
├── main.py
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── ARCHITECTURE.md
├── DESIGN.md
└── README.md
```

## ⚙️ Setup and Installation

### Prerequisites

- Python 3.10 or later
- pip
- Git
- A Groq API key

### 1. Clone the repository

```bash
git clone https://github.com/Veereshp984/ai-customer-support-agent.git

cd ai-customer-support-agent
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Windows PowerShell**

```powershell
.\venv\Scripts\Activate.ps1
```

**Linux / macOS**

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root.

Add your Groq API key and model:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Get your API key from [Groq Console](https://console.groq.com/).

Never commit your actual `.env` file to GitHub.

### 5. Run the CLI application

```bash
python main.py
```

Enter a customer support request when prompted.

### 6. Run the Streamlit Dashboard

To launch the web interface:

```bash
streamlit run app.py
```

Open the URL displayed in the terminal, usually:

```text
http://localhost:8501
```

The dashboard allows users to:

- Submit customer support requests.
- Explore synthetic demo customer records.
- View the LLM-generated investigation plan.
- Inspect tool execution results.
- Review the final customer-facing response.
- View support ticket details.
- Download the structured JSON investigation report.

## 💬 Example Usage

**Customer Request:**

```text
Customer ID is CUST1001 and order ID is ORD1001.
I ordered a laptop and my payment was deducted twice.
Please investigate and help me resolve this.
```

**Investigation Workflow:**

1. The LLM generates an investigation plan.
2. The agent retrieves customer details.
3. It checks the order information.
4. It investigates successful payment transactions.
5. It searches the duplicate-payment policy.
6. It creates a support ticket when the investigation and policy justify escalation.
7. It generates a customer-facing response and structured report.

**Example Investigation Result:**

- Order: ORD1001
- Product: Laptop
- Order Amount: ₹55,000
- Successful Transactions: 2
- Investigation Finding: Possible duplicate payment
- Escalation Department: Billing Team
- Priority: High

The Billing Team must verify the transactions before any refund is approved.

## 🔧 Available Tools

| Tool | Responsibility |
|---|---|
| `lookup_customer` | Retrieves customer records |
| `lookup_order` | Retrieves order details |
| `check_payment` | Checks payment transactions |
| `search_knowledge_base` | Searches relevant support policies |
| `create_support_ticket` | Creates a local support ticket |

The LLM decides which tools to call based on the customer's request and the results returned by previous tools.

## 🛡️ Error Handling and Recovery

The agent includes safeguards for unexpected tool behavior:

- Handles unknown tool names and invalid arguments.
- Detects failed tool executions.
- Prevents repeated identical failed tool calls.
- Allows controlled correction of ticket-validation failures.
- Prevents repeated ticket creation after an actual ticket-tool execution failure.
- Avoids generating unsupported escalation or refund claims.

If a required tool fails, the agent reports the limitation rather than inventing missing information.

## 📊 Sample Execution Logs

The `logs/` directory contains sample executions:

- `01_successful_investigation.log` — demonstrates successful planning, tool orchestration, investigation, and report generation.
- `02_tool_failure_recovery.log` — demonstrates tool failure detection and repeated-call prevention.

## 🧪 Running Tests

Run the complete automated test suite:

```bash
python -m pytest -q
```

Run individual tests when needed:

```bash
python -m tests.test_agent
python -m tests.test_agent_recovery
python -m tests.test_ticket_validation
python -m tests.test_executor_recovery
```

The end-to-end agent test uses a mocked ticket tool to test orchestration without creating a real ticket.

The application itself uses the local ticket generator, which writes generated tickets to `outputs/support_tickets.json`.

## 🔒 Data and Implementation Notes

- The project uses synthetic customer, order, payment, and policy records.
- The knowledge base currently uses keyword-based JSON policy search, not embedding-based vector retrieval.
- Support tickets are stored locally in JSON; no external ticketing platform is integrated.
- Payment investigation identifies possible duplicate transactions; it does not independently prove that a duplicate charge occurred.
- Refund processing and real payment operations are not integrated.
- Customer identity verification is not implemented.

## 🎯 Project Objective

This project demonstrates how LLMs can be used to build autonomous, tool-using support agents capable of planning investigations, interacting with multiple tools, recovering from failures, and producing structured outputs.

The focus is on practical agent engineering, tool orchestration, reliability, and responsible handling of customer information.