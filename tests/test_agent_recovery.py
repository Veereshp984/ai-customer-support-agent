from types import SimpleNamespace
from unittest.mock import patch, MagicMock

from agent.agent import run_agent


class MockToolCall:
    def __init__(self):
        self.id = "call_001"
        self.function = SimpleNamespace(
            name="lookup_customer",
            arguments='{"customer_id": "CUST1001"}'
        )


class MockMessage:
    def __init__(self, tool_calls=None, content=None):
        self.tool_calls = tool_calls
        self.content = content

    def model_dump(self, exclude_none=True):
        return {
            "role": "assistant",
            "content": self.content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in (self.tool_calls or [])
            ]
        }


def test_agent_recovery():

    print("\nTest: Agent repeated tool-call protection")

    failed_tool_call = MockToolCall()

    first_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=MockMessage(
                    tool_calls=[failed_tool_call]
                )
            )
        ]
    )

    second_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=MockMessage(
                    tool_calls=[failed_tool_call]
                )
            )
        ]
    )

    final_response = SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=MockMessage(
                    content=(
                        "I could not retrieve customer details "
                        "because the customer lookup tool failed."
                    )
                )
            )
        ]
    )

    mock_llm = MagicMock()

    mock_llm.chat.completions.create.side_effect = [
        first_response,
        second_response,
        final_response
    ]

    mock_plan = {
        "goal": "Investigate customer issue",
        "steps": [
            {
                "step": 1,
                "action": "Find customer",
                "tool": "lookup_customer"
            }
        ]
    }

    with patch(
        "agent.agent.client",
        mock_llm
    ), patch(
        "agent.agent.create_plan",
        return_value={
            "success": True,
            "plan": mock_plan
        }
    ), patch(
        "agent.agent.execute_llm_tool_call",
        return_value={
            "tool_name": "lookup_customer",
            "arguments": {
                "customer_id": "CUST1001"
            },
            "result": {
                "success": False,
                "error": "Customer database unavailable."
            }
        }
    ) as mock_execute:

        result = run_agent(
            "Please investigate my order."
        )

    print("\nFinal agent response:")
    print(result["response"])

    print("\nExecution trace:")
    for entry in result["execution_trace"]:
        print(entry)

    # Executor should execute the original failed call only once
    assert mock_execute.call_count == 1

    # Original failure and repeated-call block
    assert len(result["execution_trace"]) == 2

    assert result["execution_trace"][0]["success"] is False
    assert result["execution_trace"][1]["success"] is False

    # Original arguments must be preserved
    assert result["execution_trace"][1]["arguments"] == {
        "customer_id": "CUST1001"
    }

    # Agent should produce a final response
    assert result["success"] is True
    assert result["response"] is not None

    # Failed investigation should not be reported as completed
    assert result["report"]["status"] == "needs_attention"

    assert result["report"]["support_ticket"] is None

    # Three LLM responses: first call, repeated call, final response
    assert mock_llm.chat.completions.create.call_count == 3

    print("\nAll agent recovery assertions passed!")


if __name__ == "__main__":
    test_agent_recovery()
