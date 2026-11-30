from agent.planner import create_plan


def test_planner():

    customer_request = (
        "Customer ID is CUST1001 and order ID is ORD1001. "
        "I ordered a laptop and my payment was deducted twice. "
        "Please investigate and help me resolve this."
    )

    result = create_plan(customer_request)

    print("\nPlanner result:")
    print(result)

    if result["success"]:
        print("\nGenerated action plan:")

        for step in result["plan"]["steps"]:
            print(
                f"Step {step['step']}: "
                f"{step['action']} "
                f"(Tool: {step['tool']})"
            )


if __name__ == "__main__":
    test_planner()