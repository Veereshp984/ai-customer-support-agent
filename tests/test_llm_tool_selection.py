import json

from config import client, GROQ_MODEL
from agent.tool_definitions import TOOLS


def test_llm_tool_selection():

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an AI customer support agent. "
                    "Choose the most appropriate tool based on "
                    "the customer's complaint. Do not invent IDs."
                )
            },
            {
                "role": "user",
                "content": (
                    "Customer ID is CUST1001 and order ID is ORD1001. "
                    "The customer says they were charged twice "
                    "for their laptop order. Investigate the payments."
                )
            }
        ],
        tools=TOOLS,
        tool_choice="auto",
        temperature=0
    )

    message = response.choices[0].message

    if message.tool_calls:
        for tool_call in message.tool_calls:

            print("\nLLM selected tool:")
            print(tool_call.function.name)

            print("\nArguments selected by LLM:")
            print(json.loads(tool_call.function.arguments))

    else:
        print("LLM did not request a tool.")
        print(message.content)


if __name__ == "__main__":
    test_llm_tool_selection()