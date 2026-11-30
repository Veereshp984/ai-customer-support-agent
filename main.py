from agent.agent import run_agent


def main():
    print("=" * 60)
    print("       AI CUSTOMER SUPPORT AGENT")
    print("=" * 60)

    customer_request = input(
        "\nDescribe your issue: "
    ).strip()

    if not customer_request:
        print("\nPlease enter a valid customer request.")
        return

    print("\nInvestigating your request...\n")

    try:
        result = run_agent(customer_request)

        if not result.get("success"):
            print("\nInvestigation could not be completed.")
            print(result.get("error", "Unknown error"))
            return

        print("\n========== CUSTOMER SUPPORT RESPONSE ==========\n")
        print(result.get("response", "No response generated."))

        print("\n========== REPORT STATUS ==========")
        report = result.get("report", {})
        print(f"Status: {report.get('status', 'unknown')}")

        ticket = report.get("support_ticket")

        if ticket:
            print(f"Ticket ID: {ticket.get('ticket_id')}")
        else:
            print("Support ticket: Not created")

    except Exception as error:
        print("\nAn unexpected error occurred.")
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
