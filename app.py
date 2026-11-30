
import json
import streamlit as st

from agent.agent import run_agent


st.set_page_config(
    page_title="AI Customer Support Dashboard",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 2rem;
            padding-bottom: 3rem;
            max-width: 1250px;
        }

        .dashboard-title {
            font-size: 2rem;
            font-weight: 750;
            letter-spacing: -1px;
            color: #f8fafc;
        }

        .dashboard-subtitle {
            color: #94a3b8;
            font-size: 0.95rem;
            margin-top: 8px;
        }

        .ticket-card {
            background: rgba(37, 99, 235, 0.10);
            border: 1px solid rgba(59, 130, 246, 0.45);
            border-radius: 12px;
            padding: 20px;
        }

        .ticket-id {
            font-size: 1.5rem;
            font-weight: 750;
            color: #60a5fa;
        }

        div[data-testid="stMetric"] {
            background: rgba(100, 116, 139, 0.08);
            border: 1px solid rgba(148, 163, 184, 0.15);
            padding: 16px;
            border-radius: 12px;
        }

        div.stButton > button {
            border-radius: 9px;
            font-weight: 600;
            min-height: 45px;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


with st.sidebar:
    st.markdown("## 🤖 Support Agent")
    st.caption("Autonomous AI investigation system")
    st.divider()

    st.markdown("### System information")
    st.markdown("**Agent configured**")
    st.markdown("Groq LLM")
    st.markdown("Python")
    st.markdown("Five specialized tools")
    st.divider()

    st.markdown("### Available tools")

    available_tools = [
        ("Customer Lookup", "Find customer records"),
        ("Order Lookup", "Retrieve order information"),
        ("Payment Checker", "Inspect payment transactions"),
        ("Knowledge Base", "Search support policies"),
        ("Ticket Generator", "Create support tickets"),
    ]

    for name, description in available_tools:
        with st.expander(name):
            st.caption(description)

    st.divider()
    st.caption("AI Customer Support Agent")


header_left, header_right = st.columns([4, 1])

with header_left:
    st.markdown(
        '<div class="dashboard-title">'
        '🤖 AI Customer Support Dashboard'
        '</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="dashboard-subtitle">'
        'LLM-powered autonomous customer issue investigation'
        '</div>',
        unsafe_allow_html=True,
    )

with header_right:
    st.success("Agent Ready")

st.divider()


demo_cases = {
    "Duplicate payment — Laptop": {
        "customer_id": "CUST1001",
        "order_id": "ORD1001",
        "product": "Laptop",
        "amount": "₹55,000",
        "query": (
            "My customer ID is CUST1001 and my order ID is ORD1001. "
            "I ordered a laptop worth ₹55,000, but the amount appears "
            "to have been deducted twice. Please investigate the "
            "customer details, verify the order and payment transactions, "
            "check the duplicate payment policy, and take appropriate action."
        ),
    },
    "Delivery enquiry — Smartphone": {
        "customer_id": "CUST1002",
        "order_id": "ORD1002",
        "product": "Smartphone",
        "amount": "₹30,000",
        "query": (
            "My customer ID is CUST1002 and my order ID is ORD1002. "
            "I ordered a smartphone and want to know its delivery status. "
            "Please check my order details and the applicable delivery policy."
        ),
    },
    "Order status — Keyboard": {
        "customer_id": "CUST1003",
        "order_id": "ORD1004",
        "product": "Keyboard",
        "amount": "₹2,500",
        "query": (
            "My customer ID is CUST1003 and my order ID is ORD1004. "
            "Please check my keyboard order status, expected delivery date, "
            "and provide the latest available information."
        ),
    },
}


st.markdown("### 🧪 Demo Customer Data")
st.caption(
    "Explore the synthetic customer records provided for testing this agent."
)

with st.expander("View available demo customers and orders"):
    for case_name, details in demo_cases.items():
        st.markdown(f"**{case_name}**")

        col1, col2, col3 = st.columns(3)
        col1.caption(f"Customer: {details['customer_id']}")
        col2.caption(f"Order: {details['order_id']}")
        col3.caption(
            f"{details['product']} · {details['amount']}"
        )

        st.divider()

    st.caption(
        "These are synthetic records created for demonstration. "
        "They do not represent real customers or transactions."
    )


st.markdown("### 💬 Customer Request")

selected_demo = st.selectbox(
    "Choose a sample scenario",
    options=list(demo_cases.keys()),
    key="demo_choice",
)

if st.button("Load Sample Query", use_container_width=True):
    st.session_state["customer_request"] = (
        demo_cases[selected_demo]["query"]
    )

customer_request = st.text_area(
    "Describe the customer's issue",
    placeholder=(
        "Example: My payment was deducted twice "
        "for order ORD1001. Please investigate."
    ),
    height=120,
    label_visibility="collapsed",
    key="customer_request",
)


button_col, info_col = st.columns([1, 3])

with button_col:
    investigate = st.button(
        "🔍 Investigate Issue",
        type="primary",
        use_container_width=True,
    )

with info_col:
    st.caption(
        "The AI agent will plan the investigation, "
        "select tools and generate a structured report."
    )


if investigate:
    if not customer_request.strip():
        st.warning("Please enter a customer support request.")
    else:
        st.session_state.pop("agent_result", None)

        try:
            with st.spinner(
                "🤖 AI agent is planning and investigating..."
            ):
                result = run_agent(customer_request.strip())

            if not result.get("success"):
                st.error(
                    result.get(
                        "error",
                        "The investigation could not be completed.",
                    )
                )
            else:
                st.session_state["agent_result"] = result

        except Exception as error:
            st.error(f"Unexpected error: {error}")


if "agent_result" in st.session_state:
    result = st.session_state["agent_result"]

    plan = result.get("plan", {})
    trace = result.get("execution_trace", [])
    report = result.get("report", {})
    ticket = report.get("support_ticket")
    response = result.get("response", "")

    st.divider()
    st.markdown("### 📊 Investigation Overview")

    total_tools = len(trace)
    successful_tools = sum(
        1 for item in trace if item.get("success")
    )
    failed_tools = total_tools - successful_tools
    status = report.get("status", "unknown")

    metric1, metric2, metric3, metric4 = st.columns(4)

    metric1.metric("Tools Executed", total_tools)
    metric2.metric("Successful", successful_tools)
    metric3.metric("Failed", failed_tools)
    metric4.metric(
        "Investigation Status",
        status.replace("_", " ").title(),
    )

    st.divider()
    st.markdown("### 🧭 AI Investigation Plan")
    st.caption("The LLM generated this plan before executing tools.")

    st.info(plan.get("goal", "No goal available."))

    for step in plan.get("steps", []):
        step_number = step.get("step", "?")
        action = step.get("action", "No action")
        tool = step.get("tool", "No tool")

        with st.container(border=True):
            left, right = st.columns([4, 1])
            left.markdown(f"**Step {step_number} — {action}**")
            right.caption(f"🔧 `{tool}`")

    st.divider()
    st.markdown("### ⚙️ Tool Execution Timeline")
    st.caption(
        "Actual tool calls and results returned during execution."
    )

    if not trace:
        st.info("No tools were executed.")

    for item in trace:
        tool_name = item.get("tool", "Unknown tool")
        success = item.get("success", False)
        iteration = item.get("iteration", "?")

        status_icon = "✅" if success else "❌"
        status_text = "Successful" if success else "Failed"

        with st.expander(
            f"{status_icon} Iteration {iteration}: "
            f"{tool_name} — {status_text}"
        ):
            st.markdown("**Arguments**")
            st.json(item.get("arguments", {}))

            st.markdown("**Result**")
            st.json(item.get("result", {}))

    st.divider()
    st.markdown("### 💬 Customer Support Response")

    if response:
        st.markdown(response)
    else:
        st.info("No customer response was generated.")

    st.divider()
    st.markdown("### 🎫 Support Ticket")

    if ticket:
        ticket_id = ticket.get("ticket_id", "Not available")

        st.markdown(
            f'<div class="ticket-card">'
            f'<div class="ticket-id">{ticket_id}</div>'
            f'<div>Support ticket created successfully.</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.write(f"**Status:** {ticket.get('status', 'Not specified')}")
        st.write(f"**Priority:** {ticket.get('priority', 'Not specified')}")
    else:
        st.info("No support ticket was created for this investigation.")

    st.divider()
    st.markdown("### 📄 Structured JSON Report")

    with st.expander("View complete JSON report"):
        st.json(report)

    report_json = json.dumps(
        report,
        indent=4,
        ensure_ascii=False,
    )

    st.download_button(
        "⬇️ Download Investigation Report",
        data=report_json,
        file_name="support_investigation_report.json",
        mime="application/json",
        use_container_width=True,
    )


st.divider()
st.caption(
    "AI Customer Support Agent | Built with Python, "
    "Streamlit and Groq LLM"
)
