
import json

from config import client, GROQ_MODEL


def create_plan(customer_request: str) -> dict:
    """
    Generate an action plan based on the customer's request.
    """

    system_prompt = """
    You are an AI customer support planning assistant.

    Your task is to understand the customer's request
    and create a step-by-step action plan.

    Identify:
    1. The customer's main goal.
    2. The tools required to investigate the issue.
    3. The sequence of actions.

    Available tools:
    - lookup_customer
    - lookup_order
    - check_payment
    - search_knowledge_base
    - create_support_ticket

    Return only valid JSON in this format:

    {
        "goal": "Brief description of the goal",
        "steps": [
            {
                "step": 1,
                "action": "What needs to be done",
                "tool": "Tool name"
            }
        ]
    }

    Important rules:
    - Do not invent customer IDs or order IDs.
    - Do not include tools that are irrelevant to the request.
    - Investigate the issue before recommending a resolution.
    - Search relevant support policies before deciding the next action.
    - Do not create a support ticket before gathering sufficient evidence.
    - Do not assume a duplicate payment is confirmed merely because
      two transactions have the same amount.
    - Do not promise or initiate a refund.
    - A support ticket may be proposed only when the evidence and
      applicable policy justify escalation.
    """

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": customer_request
                }
            ],
            temperature=0
        )

        plan_text = response.choices[0].message.content

        plan = json.loads(plan_text)

        if not isinstance(plan, dict):
            raise ValueError("Planner response must be a JSON object.")

        if not isinstance(plan.get("steps"), list):
            raise ValueError("Plan must contain a steps list.")

        return {
            "success": True,
            "plan": plan
        }

    except json.JSONDecodeError:
        return {
            "success": False,
            "error": "LLM returned invalid JSON."
        }

    except Exception as error:
        return {
            "success": False,
            "error": f"Planning failed: {error}"
        }
