from config import client, GROQ_MODEL
from agent.tool_definitions import TOOLS
from agent.executor import execute_llm_tool_call


def test_executor():

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a customer support agent. "
                    "Use the available tools to investigate complaints."
                )
            },
            {
                "role": "user",
                "content": (
                    "Customer ID is CUST1001 and order ID is ORD1001. "
                    "The customer says they were charged twice. "
                    "Investigate the payment."
                )
            }
        ],
        tools=TOOLS,
        tool_choice="auto",
        temperature=0
    )

    message = response.choices[0].message
    investigation_results = {}

    if message.tool_calls:

        for tool_call in message.tool_calls:

            print("\nLLM selected:", tool_call.function.name)

            result = execute_llm_tool_call(
                tool_call,
                investigation_results
            )

            print("\nTool execution result:")
            print(result)

            tool_result = result.get("result", result)

            if (
                isinstance(tool_result, dict)
                and tool_result.get("success") is True
            ):
                investigation_results[tool_call.function.name] = tool_result

    else:
        print("LLM did not request a tool.")
        print(message.content)


if __name__ == "__main__":
    test_executor()